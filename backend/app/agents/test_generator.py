"""
Test Case Generator Agent - Generates comprehensive test cases using RAG
"""
import requests
import json
import re
from typing import List, Dict, Any
import asyncio

from app.agents.base import BaseAgent
from app.agents.context_analyzer import ContextAnalyzerAgent
from app.models.schemas import (
    AgentContext, TestCase, TestCasePriority, 
    TestCaseType
)
from app.core.config import settings


class TestCaseGeneratorAgent(BaseAgent):
    """Agent responsible for generating test cases"""
    
    def __init__(self, context_analyzer: ContextAnalyzerAgent):
        super().__init__("TestCaseGenerator")
        self.context_analyzer = context_analyzer
        self.ollama_base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.test_case_counter = {}
    
    async def execute(self, context: AgentContext) -> AgentContext:
        """Generate test cases for all identified features"""
        
        # Validate input
        self.validate_context(context, ['features'])
        
        if not context.features:
            self.logger.warning("No features found to generate test cases")
            return context
        
        # Get configuration options from metadata
        options = context.metadata.get('options', {})
        test_case_count = options.get('testCaseCount', 0)  # 0 = generate all possible
        include_positive = options.get('includePositive', True)
        include_negative = options.get('includeNegative', True)
        include_corner = options.get('includeCorner', True)
        detail_level = options.get('detailLevel', 'standard')
        
        # If testCaseCount is 0, use default settings for min/max
        if test_case_count == 0:
            # Generate all possible - use larger limits
            max_cases_per_type = 10
            min_cases_per_type = 3
        else:
            # Distribute the count across test types
            # If only 1 type is enabled, all go there
            # If multiple types, split evenly
            enabled_types = sum([include_positive, include_negative, include_corner])
            if enabled_types > 0:
                max_cases_per_type = max(1, test_case_count // enabled_types)
                min_cases_per_type = max(1, test_case_count // enabled_types)
            else:
                max_cases_per_type = test_case_count
                min_cases_per_type = test_case_count
        
        self.logger.info(f"Generation options: testCaseCount={test_case_count}, "
                        f"max_per_type={max_cases_per_type}, min_per_type={min_cases_per_type}, "
                        f"positive={include_positive}, negative={include_negative}, "
                        f"corner={include_corner}, detail={detail_level}")
        
        # Generate test cases for each feature
        all_test_cases = []
        
        for feature in context.features:
            self.logger.info(f"Generating test cases for feature: {feature}")
            
            # Retrieve relevant context for this feature
            relevant_context = await self.context_analyzer.retrieve_context(
                query=feature,
                session_id=context.session_id,
                top_k=settings.TOP_K_RETRIEVAL
            )
            
            # Generate different types of test cases based on options
            feature_test_cases = []
            
            if include_positive:
                positive_cases = await self._generate_positive_cases(
                    feature, "\n\n".join(relevant_context), context.session_id, min_cases_per_type, detail_level
                )
                feature_test_cases.extend(positive_cases)
            
            if include_negative:
                negative_cases = await self._generate_negative_cases(
                    feature, "\n\n".join(relevant_context), context.session_id, min_cases_per_type, detail_level
                )
                feature_test_cases.extend(negative_cases)
            
            if include_corner:
                corner_cases = await self._generate_corner_cases(
                    feature, "\n\n".join(relevant_context), context.session_id, detail_level
                )
                feature_test_cases.extend(corner_cases)
            
            # Limit to specified test case count per feature if set
            if test_case_count > 0 and len(feature_test_cases) > test_case_count:
                # Prioritize by keeping high priority cases first
                feature_test_cases.sort(key=lambda tc: (
                    0 if tc.priority == TestCasePriority.HIGH else
                    1 if tc.priority == TestCasePriority.MEDIUM else 2
                ))
                feature_test_cases = feature_test_cases[:test_case_count]
            
            all_test_cases.extend(feature_test_cases)
        
        context.test_cases = all_test_cases
        context.metadata['total_test_cases'] = len(all_test_cases)
        context.metadata['generation_config'] = options
        
        self.logger.info(f"Generated {len(all_test_cases)} test cases")
        
        return context
    
    
    def _get_detail_instruction(self, detail_level: str) -> str:
        """Get detail level instruction for LLM prompt"""
        if detail_level == 'brief':
            return "Keep descriptions concise and steps minimal (3-5 steps maximum)."
        elif detail_level == 'detailed':
            return "Provide comprehensive descriptions and detailed step-by-step instructions (7-10 steps). Include edge cases and validations in each step."
        else:  # standard
            return "Provide clear descriptions and standard step-by-step instructions (5-7 steps)."
    
    async def _generate_test_cases_for_feature(
        self,
        feature: str,
        context_chunks: List[str],
        session_id: str
    ) -> List[TestCase]:
        """Generate all types of test cases for a feature"""
        
        test_cases = []
        
        # Combine context chunks
        context_text = "\n\n".join(context_chunks)
        
        # Generate positive test cases
        positive_cases = await self._generate_positive_cases(
            feature, context_text, session_id
        )
        test_cases.extend(positive_cases)
        
        # Generate negative test cases
        negative_cases = await self._generate_negative_cases(
            feature, context_text, session_id
        )
        test_cases.extend(negative_cases)
        
        # Generate corner/edge cases
        corner_cases = await self._generate_corner_cases(
            feature, context_text, session_id
        )
        test_cases.extend(corner_cases)
        
        return test_cases
    
    async def _generate_positive_cases(
        self,
        feature: str,
        context: str,
        session_id: str,
        min_cases: int = None,
        detail_level: str = 'standard'
    ) -> List[TestCase]:
        """Generate positive test cases"""
        
        if min_cases is None:
            min_cases = settings.MIN_TEST_CASES_PER_FEATURE
        
        detail_instruction = self._get_detail_instruction(detail_level)
        
        prompt = f"""You are a QA engineer creating positive test cases. Based on the following feature and requirements, generate {min_cases} positive test cases.

Feature: {feature}

Requirements Context:
{context[:2000]}

Generate positive test cases that verify the feature works correctly under normal conditions.

{detail_instruction}

For each test case, provide:
1. A brief description
2. Step-by-step instructions (as a numbered list)
3. Required test data (as key-value pairs)
4. Expected output/result

Format your response EXACTLY as follows for each test case:

TEST_CASE_START
Description: [brief description]
Steps:
1. [step 1]
2. [step 2]
...
TestData:
key1: value1
key2: value2
...
ExpectedOutput: [expected result]
TEST_CASE_END

Generate {min_cases} test cases:"""

        response = await self._call_llm(prompt)
        test_cases = self._parse_test_cases(
            response, feature, TestCaseType.POSITIVE, session_id
        )
        
        return test_cases
    
    async def _generate_negative_cases(
        self,
        feature: str,
        context: str,
        session_id: str,
        min_cases: int = None,
        detail_level: str = 'standard'
    ) -> List[TestCase]:
        """Generate negative test cases"""
        
        if min_cases is None:
            min_cases = settings.MIN_TEST_CASES_PER_FEATURE
        
        detail_instruction = self._get_detail_instruction(detail_level)
        
        prompt = f"""You are a QA engineer creating negative test cases. Based on the following feature and requirements, generate {min_cases} negative test cases.

Feature: {feature}

Requirements Context:
{context[:2000]}

Generate negative test cases that verify the feature handles invalid inputs, errors, and unexpected conditions correctly.

{detail_instruction}

Consider:
- Invalid input values
- Missing required fields
- Unauthorized access
- Validation errors
- Business rule violations

For each test case, provide:
1. A brief description
2. Step-by-step instructions
3. Required test data (including invalid data)
4. Expected output/error message

Format your response EXACTLY as follows for each test case:

TEST_CASE_START
Description: [brief description]
Steps:
1. [step 1]
2. [step 2]
...
TestData:
key1: value1
key2: value2
...
ExpectedOutput: [expected error/behavior]
TEST_CASE_END

Generate {min_cases} test cases:"""

        response = await self._call_llm(prompt)
        test_cases = self._parse_test_cases(
            response, feature, TestCaseType.NEGATIVE, session_id
        )
        
        return test_cases
    
    async def _generate_corner_cases(
        self,
        feature: str,
        context: str,
        session_id: str,
        detail_level: str = 'standard'
    ) -> List[TestCase]:
        """Generate corner and edge test cases"""
        
        detail_instruction = self._get_detail_instruction(detail_level)
        
        prompt = f"""You are a QA engineer creating corner/edge test cases. Based on the following feature and requirements, generate 2 corner/edge test cases.

Feature: {feature}

Requirements Context:
{context[:2000]}

Generate corner/edge test cases that test boundary conditions, extreme values, and unusual scenarios.

{detail_instruction}

Consider:
- Boundary values (min/max)
- Empty or null inputs
- Very large datasets
- Special characters
- Race conditions
- Timeout scenarios

For each test case, provide:
1. A brief description
2. Step-by-step instructions
3. Required test data
4. Expected output

Format your response EXACTLY as follows for each test case:

TEST_CASE_START
Description: [brief description]
Steps:
1. [step 1]
2. [step 2]
...
TestData:
key1: value1
key2: value2
...
ExpectedOutput: [expected result]
TEST_CASE_END

Generate 2 test cases:"""

        response = await self._call_llm(prompt)
        test_cases = self._parse_test_cases(
            response, feature, TestCaseType.CORNER, session_id
        )
        
        return test_cases
    
    async def _call_llm(self, prompt: str) -> str:
        """Call Ollama LLM API with optimized settings"""
        try:
            url = f"{self.ollama_base_url}/api/generate"
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.5,  # Reduced for faster, more focused generation
                    "top_p": 0.8,  # Reduced for faster generation
                    "num_predict": 1500,  # Reduced from 2000
                    "num_ctx": 2048  # Reduced context window for speed
                }
            }
            
            response = requests.post(url, json=payload, timeout=settings.OLLAMA_TIMEOUT)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '')
            
        except Exception as e:
            self.logger.error(f"Error calling LLM: {str(e)}")
            return ""
    
    def _parse_test_cases(
        self,
        llm_response: str,
        feature: str,
        test_type: TestCaseType,
        session_id: str
    ) -> List[TestCase]:
        """Parse test cases from LLM response"""
        
        test_cases = []
        
        # Split by TEST_CASE_START and TEST_CASE_END markers
        pattern = r'TEST_CASE_START(.*?)TEST_CASE_END'
        matches = re.findall(pattern, llm_response, re.DOTALL)
        
        for idx, match in enumerate(matches):
            try:
                test_case = self._parse_single_test_case(
                    match, feature, test_type, session_id, idx
                )
                if test_case:
                    test_cases.append(test_case)
            except Exception as e:
                self.logger.warning(f"Failed to parse test case {idx}: {str(e)}")
                continue
        
        return test_cases
    
    def _parse_single_test_case(
        self,
        text: str,
        feature: str,
        test_type: TestCaseType,
        session_id: str,
        index: int
    ) -> TestCase:
        """Parse a single test case from text"""
        
        # Extract description
        desc_match = re.search(r'Description:\s*(.+?)(?=Steps:|TestData:|ExpectedOutput:|$)', 
                               text, re.DOTALL)
        description = desc_match.group(1).strip() if desc_match else f"{feature} test case"
        
        # Extract steps
        steps_match = re.search(r'Steps:\s*(.+?)(?=TestData:|ExpectedOutput:|$)', 
                                text, re.DOTALL)
        steps = []
        if steps_match:
            steps_text = steps_match.group(1).strip()
            # Parse numbered or bulleted steps
            step_lines = re.findall(r'(?:^\d+\.|\-|\*)\s*(.+)$', steps_text, re.MULTILINE)
            steps = [s.strip() for s in step_lines if s.strip()]
        
        if not steps:
            steps = [description]
        
        # Extract test data
        testdata_match = re.search(r'TestData:\s*(.+?)(?=ExpectedOutput:|$)', 
                                    text, re.DOTALL)
        test_data = {}
        if testdata_match:
            testdata_text = testdata_match.group(1).strip()
            # Parse key-value pairs
            for line in testdata_text.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    test_data[key.strip()] = value.strip()
        
        # Extract expected output
        expected_match = re.search(r'ExpectedOutput:\s*(.+?)$', text, re.DOTALL)
        expected_output = expected_match.group(1).strip() if expected_match else "Verify the feature works as expected"
        
        # Generate test case ID
        feature_abbr = self._get_feature_abbreviation(feature)
        type_abbr = test_type.value[:3]
        
        # Get counter for this session and feature
        counter_key = f"{session_id}_{feature_abbr}"
        if counter_key not in self.test_case_counter:
            self.test_case_counter[counter_key] = 1
        else:
            self.test_case_counter[counter_key] += 1
        
        test_case_id = f"TC_{feature_abbr}_{type_abbr}_{self.test_case_counter[counter_key]:03d}"
        
        # Determine priority
        priority = self._determine_priority(description, feature, test_type)
        
        return TestCase(
            test_case_id=test_case_id,
            description=description,
            steps=steps,
            test_data=test_data,
            expected_output=expected_output,
            priority=priority,
            type=test_type,
            feature=feature,
            tags=[test_type.value.lower(), feature.lower()[:20]]
        )
    
    def _get_feature_abbreviation(self, feature: str) -> str:
        """Generate abbreviation from feature name"""
        words = feature.split()
        if len(words) >= 2:
            abbr = ''.join([w[0].upper() for w in words[:3]])
        else:
            abbr = feature[:3].upper()
        return abbr
    
    def _determine_priority(
        self,
        description: str,
        feature: str,
        test_type: TestCaseType
    ) -> TestCasePriority:
        """Determine test case priority based on keywords"""
        
        text = (description + " " + feature).lower()
        
        # Check for high priority keywords
        for keyword in settings.HIGH_PRIORITY_KEYWORDS:
            if keyword.lower() in text:
                return TestCasePriority.HIGH
        
        # Check for medium priority keywords
        for keyword in settings.MEDIUM_PRIORITY_KEYWORDS:
            if keyword.lower() in text:
                return TestCasePriority.MEDIUM
        
        # Negative and corner cases are typically medium to high priority
        if test_type in [TestCaseType.NEGATIVE, TestCaseType.CORNER]:
            return TestCasePriority.MEDIUM
        
        return TestCasePriority.LOW
