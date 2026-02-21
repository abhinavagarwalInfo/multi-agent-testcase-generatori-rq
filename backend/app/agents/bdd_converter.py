"""
BDD Converter Agent - Converts test cases to Gherkin/BDD format
"""
from typing import List, Dict
from collections import defaultdict
from pathlib import Path

from app.agents.base import BaseAgent
from app.models.schemas import AgentContext, TestCase, TestCaseType


class BDDConverterAgent(BaseAgent):
    """Agent responsible for converting test cases to BDD/Gherkin format"""
    
    def __init__(self):
        super().__init__("BDDConverter")
    
    async def execute(self, context: AgentContext) -> AgentContext:
        """Convert test cases to BDD format and organize by feature"""
        
        # Validate input
        self.validate_context(context, ['test_cases'])
        
        if not context.test_cases:
            self.logger.warning("No test cases to convert to BDD")
            return context
        
        self.logger.info(f"Converting {len(context.test_cases)} test cases to BDD format")
        
        # Group test cases by feature/module
        grouped_cases = self._group_by_feature(context.test_cases)
        self.logger.info(f"Grouped into {len(grouped_cases)} features")
        
        # Convert each group to BDD format
        bdd_features = {}
        
        for feature_name, test_cases in grouped_cases.items():
            self.logger.debug(f"Converting feature: {feature_name} ({len(test_cases)} test cases)")
            feature_content = self._generate_feature_file(feature_name, test_cases)
            
            # Sanitize filename
            filename = self._sanitize_filename(feature_name)
            bdd_features[f"{filename}.feature"] = feature_content
            self.logger.debug(f"Created feature file: {filename}.feature")
        
        # Store BDD content in context
        context.metadata['bdd_features'] = bdd_features
        context.metadata['bdd_feature_count'] = len(bdd_features)
        
        self.logger.info(f"BDD conversion complete: {len(bdd_features)} feature files created")
        self.logger.debug(f"Feature files: {list(bdd_features.keys())}")
        
        return context
    
    def _group_by_feature(self, test_cases: List[TestCase]) -> Dict[str, List[TestCase]]:
        """Group test cases by feature or module"""
        
        grouped = defaultdict(list)
        
        for tc in test_cases:
            # Use feature if available, otherwise module, otherwise default
            key = tc.feature or tc.module or "General"
            grouped[key].append(tc)
        
        return dict(grouped)
    
    def _generate_feature_file(self, feature_name: str, test_cases: List[TestCase]) -> str:
        """Generate a complete feature file in Gherkin format"""
        
        lines = []
        
        # Feature header
        lines.append(f"Feature: {feature_name}")
        lines.append(f"  As a QA engineer")
        lines.append(f"  I want to test {feature_name}")
        lines.append(f"  So that I can ensure quality and functionality")
        lines.append("")
        
        # Add background if there are common preconditions
        background = self._extract_background(test_cases)
        if background:
            lines.append("  Background:")
            for step in background:
                lines.append(f"    {step}")
            lines.append("")
        
        # Convert each test case to scenario
        for tc in test_cases:
            scenario = self._convert_to_scenario(tc)
            lines.extend(scenario)
            lines.append("")
        
        # Add scenario outlines if there are data-driven tests
        outlines = self._generate_scenario_outlines(test_cases)
        if outlines:
            lines.extend(outlines)
        
        return "\n".join(lines)
    
    def _extract_background(self, test_cases: List[TestCase]) -> List[str]:
        """Extract common preconditions as Background"""
        
        if not test_cases:
            return []
        
        # Find common preconditions across test cases
        all_preconditions = [set(tc.preconditions) for tc in test_cases if tc.preconditions]
        
        if not all_preconditions:
            return []
        
        # Find intersection of all preconditions
        common = set.intersection(*all_preconditions) if len(all_preconditions) > 1 else all_preconditions[0]
        
        # Convert to Given steps
        if common and len(common) >= 2:  # Only add background if at least 2 common steps
            background_steps = []
            for i, precond in enumerate(sorted(common)):
                keyword = "Given" if i == 0 else "And"
                background_steps.append(f"{keyword} {precond}")
            return background_steps
        
        return []
    
    def _convert_to_scenario(self, tc: TestCase) -> List[str]:
        """Convert a single test case to a BDD scenario"""
        
        lines = []
        
        # Scenario header with tags
        tags = self._generate_tags(tc)
        if tags:
            lines.append(f"  {tags}")
        
        lines.append(f"  Scenario: {tc.description}")
        
        # Add unique preconditions (not in background)
        if tc.preconditions:
            for i, precond in enumerate(tc.preconditions):
                keyword = "Given" if i == 0 else "And"
                lines.append(f"    {keyword} {precond}")
        
        # Convert steps to When/Then
        if tc.steps:
            # Categorize steps
            given_steps, when_steps, then_steps = self._categorize_steps(tc)
            
            # Add Given steps (if not covered by preconditions)
            if given_steps and not tc.preconditions:
                for i, step in enumerate(given_steps):
                    keyword = "Given" if i == 0 else "And"
                    lines.append(f"    {keyword} {step}")
            
            # Add When steps (actions)
            for i, step in enumerate(when_steps):
                keyword = "When" if i == 0 else "And"
                lines.append(f"    {keyword} {step}")
            
            # Add Then steps (assertions)
            for i, step in enumerate(then_steps):
                keyword = "Then" if i == 0 else "And"
                lines.append(f"    {keyword} {step}")
        
        # Add expected output as final Then if not already covered
        if tc.expected_output and not self._is_covered_in_steps(tc.expected_output, tc.steps):
            lines.append(f"    Then {tc.expected_output}")
        
        # Add data table if test data exists
        if tc.test_data:
            lines.append("")
            lines.extend(self._generate_data_table(tc.test_data))
        
        return lines
    
    def _categorize_steps(self, tc: TestCase) -> tuple:
        """Categorize steps into Given, When, Then"""
        
        given_steps = []
        when_steps = []
        then_steps = []
        
        # Keywords that indicate step type
        given_keywords = ['navigate', 'open', 'go to', 'access', 'visit', 'logged in', 'on the']
        when_keywords = ['click', 'enter', 'type', 'select', 'submit', 'press', 'fill', 'input', 'choose', 'upload']
        then_keywords = ['verify', 'should', 'see', 'display', 'show', 'appear', 'redirect', 'confirm', 'validate', 'check']
        
        for step in tc.steps:
            step_lower = step.lower()
            
            # Check for verification/assertion keywords
            if any(keyword in step_lower for keyword in then_keywords):
                then_steps.append(step)
            # Check for action keywords
            elif any(keyword in step_lower for keyword in when_keywords):
                when_steps.append(step)
            # Check for setup keywords
            elif any(keyword in step_lower for keyword in given_keywords):
                given_steps.append(step)
            else:
                # Default: if it's early in sequence, it's setup (Given)
                # if it's late, it's assertion (Then), otherwise action (When)
                step_index = tc.steps.index(step)
                if step_index == 0:
                    given_steps.append(step)
                elif step_index == len(tc.steps) - 1:
                    then_steps.append(step)
                else:
                    when_steps.append(step)
        
        return given_steps, when_steps, then_steps
    
    def _is_covered_in_steps(self, expected_output: str, steps: List[str]) -> bool:
        """Check if expected output is already mentioned in steps"""
        
        expected_lower = expected_output.lower()
        for step in steps:
            if expected_lower in step.lower() or step.lower() in expected_lower:
                return True
        return False
    
    def _generate_tags(self, tc: TestCase) -> str:
        """Generate Gherkin tags from test case metadata"""
        
        tags = []
        
        # Add priority tag
        tags.append(f"@{tc.priority.value.lower()}")
        
        # Add type tag
        tags.append(f"@{tc.type.value.lower()}")
        
        # Add custom tags
        if tc.tags:
            for tag in tc.tags[:3]:  # Limit to 3 custom tags
                sanitized_tag = tag.replace(' ', '_').replace('-', '_')
                tags.append(f"@{sanitized_tag}")
        
        # Add test case ID as tag
        tags.append(f"@{tc.test_case_id}")
        
        return " ".join(tags)
    
    def _generate_data_table(self, test_data: Dict) -> List[str]:
        """Generate Gherkin data table from test data"""
        
        if not test_data:
            return []
        
        lines = []
        lines.append("    # Test Data")
        
        # Create table header
        headers = list(test_data.keys())
        header_row = "    | " + " | ".join(headers) + " |"
        lines.append(header_row)
        
        # Create data row
        values = [str(test_data[key]) for key in headers]
        data_row = "    | " + " | ".join(values) + " |"
        lines.append(data_row)
        
        return lines
    
    def _generate_scenario_outlines(self, test_cases: List[TestCase]) -> List[str]:
        """Generate Scenario Outlines for data-driven tests"""
        
        # Group similar test cases that differ only in data
        outline_groups = self._find_outline_candidates(test_cases)
        
        if not outline_groups:
            return []
        
        lines = []
        
        for group_name, cases in outline_groups.items():
            if len(cases) < 2:  # Need at least 2 cases for outline
                continue
            
            lines.append(f"  @outline @data_driven")
            lines.append(f"  Scenario Outline: {group_name}")
            
            # Use first case as template
            template = cases[0]
            
            # Add steps with placeholders
            for i, step in enumerate(template.steps):
                keyword = self._get_step_keyword(i, len(template.steps))
                
                # Replace specific values with placeholders
                parameterized_step = self._parameterize_step(step, template.test_data)
                lines.append(f"    {keyword} {parameterized_step}")
            
            lines.append(f"    Then <expected_result>")
            lines.append("")
            
            # Add Examples table
            lines.append("    Examples:")
            
            # Generate table from all cases
            examples_table = self._generate_examples_table(cases)
            lines.extend(examples_table)
            lines.append("")
        
        return lines
    
    def _find_outline_candidates(self, test_cases: List[TestCase]) -> Dict[str, List[TestCase]]:
        """Find test cases that can be converted to scenario outlines"""
        
        # Group by similar description pattern
        groups = defaultdict(list)
        
        for tc in test_cases:
            if tc.test_data and len(tc.test_data) > 0:
                # Create a generic description by removing specific values
                generic_desc = self._generalize_description(tc.description)
                groups[generic_desc].append(tc)
        
        # Only return groups with multiple cases
        return {k: v for k, v in groups.items() if len(v) >= 2}
    
    def _generalize_description(self, description: str) -> str:
        """Remove specific values from description to find pattern"""
        
        import re
        
        # Remove numbers
        generic = re.sub(r'\d+', '<number>', description)
        
        # Remove quoted strings
        generic = re.sub(r'"[^"]*"', '<value>', generic)
        generic = re.sub(r"'[^']*'", '<value>', generic)
        
        # Remove email patterns
        generic = re.sub(r'\b[\w.-]+@[\w.-]+\.\w+\b', '<email>', generic)
        
        return generic
    
    def _parameterize_step(self, step: str, test_data: Dict) -> str:
        """Replace specific values with parameters"""
        
        parameterized = step
        
        for key, value in test_data.items():
            # Replace the value with parameter placeholder
            parameterized = parameterized.replace(str(value), f"<{key}>")
        
        return parameterized
    
    def _get_step_keyword(self, index: int, total: int) -> str:
        """Get appropriate Gherkin keyword for step"""
        
        if index == 0:
            return "Given"
        elif index < total - 1:
            return "When"
        else:
            return "Then"
    
    def _generate_examples_table(self, test_cases: List[TestCase]) -> List[str]:
        """Generate Examples table from multiple test cases"""
        
        if not test_cases:
            return []
        
        lines = []
        
        # Collect all unique keys
        all_keys = set()
        for tc in test_cases:
            if tc.test_data:
                all_keys.update(tc.test_data.keys())
        
        all_keys.add('expected_result')
        headers = sorted(all_keys)
        
        # Create header row
        header_row = "      | " + " | ".join(headers) + " |"
        lines.append(header_row)
        
        # Create data rows
        for tc in test_cases:
            values = []
            for key in headers:
                if key == 'expected_result':
                    values.append(tc.expected_output[:30] if tc.expected_output else "Success")
                elif tc.test_data and key in tc.test_data:
                    values.append(str(tc.test_data[key]))
                else:
                    values.append("")
            
            data_row = "      | " + " | ".join(values) + " |"
            lines.append(data_row)
        
        return lines
    
    def _sanitize_filename(self, name: str) -> str:
        """Sanitize feature name for filename"""
        
        import re
        
        # Remove special characters, replace spaces with underscores
        sanitized = re.sub(r'[^\w\s-]', '', name)
        sanitized = re.sub(r'[-\s]+', '_', sanitized)
        
        # Convert to lowercase
        sanitized = sanitized.lower()
        
        # Limit length
        if len(sanitized) > 50:
            sanitized = sanitized[:50]
        
        return sanitized
    
    async def export_feature_files(
        self,
        bdd_features: Dict[str, str],
        session_id: str,
        output_dir: str
    ) -> List[str]:
        """
        Export BDD features to .feature files
        
        Args:
            bdd_features: Dict of filename -> feature content
            session_id: Session identifier
            output_dir: Directory to save files
            
        Returns:
            List of created file paths
        """
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        created_files = []
        
        for filename, content in bdd_features.items():
            file_path = output_path / filename
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            created_files.append(str(file_path))
            self.logger.info(f"Created feature file: {filename}")
        
        return created_files
