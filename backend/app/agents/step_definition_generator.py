"""
Step Definition Generator Agent - Converts BDD feature files to Java step definitions
"""
import re
from typing import Dict, List, Optional
from pathlib import Path

from app.agents.base import BaseAgent
from app.models.schemas import AgentContext
from app.core.config import settings


class StepDefinitionGeneratorAgent(BaseAgent):
    """Agent responsible for generating Java step definitions from BDD features"""
    
    def __init__(self):
        super().__init__("StepDefinitionGenerator")
        
    async def execute(self, context: AgentContext) -> AgentContext:
        """Generate Java step definitions from BDD features"""
        
        # Get BDD features from metadata
        bdd_features = context.metadata.get('bdd_features', {})
        
        if not bdd_features:
            self.logger.warning("No BDD features found to generate step definitions")
            return context
        
        self.logger.info(f"Generating Java step definitions for {len(bdd_features)} feature files")
        
        # Generate step definitions for each feature file
        step_definitions = {}
        
        for feature_name, feature_content in bdd_features.items():
            self.logger.info(f"Processing feature: {feature_name}")
            
            # Extract steps from feature file
            steps = self._extract_steps_from_feature(feature_content)
            
            # Generate Java step definition class
            java_code = self._generate_java_step_definitions(
                feature_name=feature_name,
                steps=steps
            )
            
            # Store with .java extension
            class_name = self._get_class_name_from_feature(feature_name)
            step_definitions[f"{class_name}.java"] = java_code
        
        # Store step definitions in metadata
        context.metadata['step_definitions'] = step_definitions
        
        self.logger.info(f"Generated {len(step_definitions)} Java step definition files")
        
        return context
    
    def _extract_steps_from_feature(self, feature_content: str) -> List[Dict[str, str]]:
        """Extract unique steps from feature file"""
        steps = []
        seen_steps = set()  # To avoid duplicates
        
        lines = feature_content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Match Given, When, Then, And, But steps
            if re.match(r'^(Given|When|Then|And|But)\s+', line):
                # Extract the step type and text
                match = re.match(r'^(Given|When|Then|And|But)\s+(.+)$', line)
                if match:
                    step_type = match.group(1)
                    step_text = match.group(2)
                    
                    # Convert And/But to the previous step type (handled in generation)
                    if step_type in ['And', 'But']:
                        step_type = 'Given'  # Default, will be inferred from context
                    
                    # Create normalized version for duplicate detection
                    normalized_step = self._normalize_step(step_text)
                    
                    if normalized_step not in seen_steps:
                        seen_steps.add(normalized_step)
                        steps.append({
                            'type': step_type,
                            'text': step_text,
                            'normalized': normalized_step,
                            'regex': self._convert_to_cucumber_expression(step_text)
                        })
        
        return steps
    
    def _normalize_step(self, step_text: str) -> str:
        """Normalize step text by removing parameters"""
        # Replace quoted strings with placeholder
        normalized = re.sub(r'"[^"]*"', '""', step_text)
        # Replace numbers with placeholder
        normalized = re.sub(r'\b\d+\b', '0', normalized)
        return normalized
    
    def _convert_to_cucumber_expression(self, step_text: str) -> str:
        """Convert step text to Cucumber expression with parameters"""
        # Replace quoted strings with {string} parameter
        expression = re.sub(r'"([^"]*)"', '{string}', step_text)
        # Replace numbers with {int} parameter
        expression = re.sub(r'\b(\d+)\b', '{int}', expression)
        return expression
    
    def _generate_method_name(self, step_text: str) -> str:
        """Generate Java method name from step text"""
        # Remove special characters and convert to camelCase
        # Remove quotes and their content
        text = re.sub(r'"[^"]*"', '', step_text)
        # Remove special characters
        text = re.sub(r'[^\w\s]', '', text)
        # Split into words
        words = text.split()
        if not words:
            return "step"
        
        # First word lowercase, rest title case
        method_name = words[0].lower() + ''.join(word.title() for word in words[1:])
        return method_name
    
    def _get_class_name_from_feature(self, feature_name: str) -> str:
        """Generate Java class name from feature file name"""
        # Remove .feature extension
        name = feature_name.replace('.feature', '')
        # Convert to PascalCase
        words = re.findall(r'[A-Za-z][a-z]*', name)
        class_name = ''.join(word.title() for word in words)
        return f"{class_name}StepDefinitions"
    
    def _generate_java_step_definitions(self, feature_name: str, steps: List[Dict[str, str]]) -> str:
        """Generate complete Java step definition class"""
        
        class_name = self._get_class_name_from_feature(feature_name)
        
        # Group steps by type
        given_steps = [s for s in steps if s['type'] == 'Given']
        when_steps = [s for s in steps if s['type'] == 'When']
        then_steps = [s for s in steps if s['type'] == 'Then']
        
        # Generate Java code
        java_code = f'''package stepdefinitions;

import io.cucumber.java.en.Given;
import io.cucumber.java.en.When;
import io.cucumber.java.en.Then;
import io.cucumber.java.en.And;

/**
 * Step Definitions for {feature_name}
 * Auto-generated from BDD feature file
 */
public class {class_name} {{

'''
        
        # Generate Given steps
        if given_steps:
            java_code += "    // ==================== GIVEN Steps ====================\n\n"
            for step in given_steps:
                java_code += self._generate_step_method('Given', step)
        
        # Generate When steps
        if when_steps:
            java_code += "    // ==================== WHEN Steps ====================\n\n"
            for step in when_steps:
                java_code += self._generate_step_method('When', step)
        
        # Generate Then steps
        if then_steps:
            java_code += "    // ==================== THEN Steps ====================\n\n"
            for step in then_steps:
                java_code += self._generate_step_method('Then', step)
        
        java_code += "}\n"
        
        return java_code
    
    def _generate_step_method(self, step_type: str, step: Dict[str, str]) -> str:
        """Generate a single Java step definition method"""
        
        method_name = self._generate_method_name(step['text'])
        cucumber_expression = step['regex']
        
        # Extract parameters from the expression
        params = []
        param_count = 0
        
        # Count string parameters
        string_count = cucumber_expression.count('{string}')
        for i in range(string_count):
            params.append(f'String param{param_count}')
            param_count += 1
        
        # Count int parameters
        int_count = cucumber_expression.count('{int}')
        for i in range(int_count):
            params.append(f'int param{param_count}')
            param_count += 1
        
        # Join parameters
        param_string = ', '.join(params) if params else ''
        
        # Generate method
        method_code = f'''    @{step_type}("{cucumber_expression}")
    public void {method_name}({param_string}) {{
        // TODO: Implement step logic
        // Step: {step['text']}
'''
        
        # Add parameter logging
        if params:
            method_code += "        // Parameters received:\n"
            for i, param in enumerate(params):
                method_code += f'        // {param}\n'
        
        method_code += '''        throw new io.cucumber.java.PendingException("Step not yet implemented");
    }

'''
        
        return method_code
    
    async def generate_step_definitions_from_features(
        self,
        bdd_features: Dict[str, str]
    ) -> Dict[str, str]:
        """
        Public method to generate step definitions from BDD features
        Can be called directly without full context
        """
        step_definitions = {}
        
        for feature_name, feature_content in bdd_features.items():
            steps = self._extract_steps_from_feature(feature_content)
            java_code = self._generate_java_step_definitions(
                feature_name=feature_name,
                steps=steps
            )
            
            class_name = self._get_class_name_from_feature(feature_name)
            step_definitions[f"{class_name}.java"] = java_code
        
        return step_definitions
