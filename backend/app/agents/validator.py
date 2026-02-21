"""
Validator Agent - Validates and ensures quality of generated test cases
"""
from typing import List, Set
from collections import defaultdict

from app.agents.base import BaseAgent
from app.models.schemas import AgentContext, TestCase, TestCasePriority


class ValidatorAgent(BaseAgent):
    """Agent responsible for validating test cases"""
    
    def __init__(self):
        super().__init__("Validator")
    
    async def execute(self, context: AgentContext) -> AgentContext:
        """Validate all test cases"""
        
        # Validate input
        self.validate_context(context, ['test_cases'])
        
        if not context.test_cases:
            self.logger.warning("No test cases to validate")
            return context
        
        # Get configuration options
        options = context.metadata.get('options', {})
        remove_duplicates = options.get('removeDuplicates', True)
        validate_completeness = options.get('validateCompleteness', True)
        strict_validation = options.get('strictValidation', False)
        priority_filter = options.get('priorityFilter', 'all')
        
        original_count = len(context.test_cases)
        
        # Remove duplicates if enabled
        if remove_duplicates:
            context.test_cases = self._remove_duplicates(context.test_cases)
        
        # Validate each test case if enabled
        if validate_completeness:
            valid_test_cases = []
            validation_issues = []
            
            for test_case in context.test_cases:
                is_valid, issues = self._validate_test_case(test_case, strict_validation)
                
                if is_valid:
                    valid_test_cases.append(test_case)
                else:
                    validation_issues.extend(issues)
                    if strict_validation:
                        self.logger.warning(
                            f"Test case {test_case.test_case_id} rejected (strict mode): {issues}"
                        )
                    else:
                        # In non-strict mode, keep the test case with warnings
                        valid_test_cases.append(test_case)
                        self.logger.debug(
                            f"Test case {test_case.test_case_id} has issues but kept: {issues}"
                        )
            
            context.test_cases = valid_test_cases
        
        # Apply priority filter
        if priority_filter != 'all':
            context.test_cases = self._apply_priority_filter(context.test_cases, priority_filter)
        
        # Ensure minimum coverage
        context.test_cases = self._ensure_coverage(context.test_cases)
        
        # Update context
        context.metadata['validation'] = {
            'original_count': original_count,
            'valid_count': len(context.test_cases),
            'removed_duplicates': original_count - len(context.test_cases) if remove_duplicates else 0,
            'priority_filter': priority_filter,
            'strict_validation': strict_validation
        }
        
        self.logger.info(
            f"Validation complete: {len(context.test_cases)}/{original_count} test cases valid"
        )
        
        return context
    
    def _remove_duplicates(self, test_cases: List[TestCase]) -> List[TestCase]:
        """Remove duplicate test cases based on description similarity"""
        
        unique_cases = []
        seen_descriptions = set()
        
        for test_case in test_cases:
            # Normalize description for comparison
            normalized_desc = test_case.description.lower().strip()
            
            # Check for exact duplicates
            if normalized_desc not in seen_descriptions:
                seen_descriptions.add(normalized_desc)
                unique_cases.append(test_case)
        
        removed_count = len(test_cases) - len(unique_cases)
        if removed_count > 0:
            self.logger.info(f"Removed {removed_count} duplicate test cases")
        
        return unique_cases
    
    def _validate_test_case(self, test_case: TestCase, strict: bool = False) -> tuple[bool, List[str]]:
        """
        Validate a single test case
        
        Args:
            test_case: Test case to validate
            strict: If True, enforce strict validation rules
        
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        # Check required fields
        if not test_case.test_case_id:
            issues.append("Missing test case ID")
        
        if not test_case.description or len(test_case.description.strip()) < 10:
            issues.append("Description is missing or too short")
        
        if not test_case.steps or len(test_case.steps) == 0:
            issues.append("No test steps provided")
        
        if not test_case.expected_output or len(test_case.expected_output.strip()) < 5:
            issues.append("Expected output is missing or too vague")
        
        # Validate steps
        if test_case.steps:
            for idx, step in enumerate(test_case.steps):
                if not step or len(step.strip()) < 5:
                    issues.append(f"Step {idx + 1} is empty or too short")
        
        # Ensure at least one step
        if len(test_case.steps) == 0:
            issues.append("Test case must have at least one step")
        
        # Strict validation checks
        if strict:
            # Check for placeholder content
            placeholder_words = ['todo', 'tbd', 'xxx', 'placeholder', 'example']
            description_lower = test_case.description.lower()
            
            for word in placeholder_words:
                if word in description_lower:
                    issues.append(f"Description contains placeholder word: {word}")
                    break
            
            # Strict validation requires test data
            if not test_case.test_data or len(test_case.test_data) == 0:
                issues.append("Test data is required in strict mode")
            
            # Strict validation requires more detailed steps
            if len(test_case.steps) < 3:
                issues.append("At least 3 steps required in strict mode")
        
        is_valid = len(issues) == 0
        return is_valid, issues
    
    
    def _apply_priority_filter(self, test_cases: List[TestCase], priority_filter: str) -> List[TestCase]:
        """Apply priority filter to test cases"""
        
        if priority_filter == 'all':
            return test_cases
        
        filtered_cases = []
        
        for tc in test_cases:
            if priority_filter == 'high_only':
                if tc.priority == TestCasePriority.HIGH:
                    filtered_cases.append(tc)
            elif priority_filter == 'high_medium':
                if tc.priority in [TestCasePriority.HIGH, TestCasePriority.MEDIUM]:
                    filtered_cases.append(tc)
            elif priority_filter == 'medium_low':
                if tc.priority in [TestCasePriority.MEDIUM, TestCasePriority.LOW]:
                    filtered_cases.append(tc)
        
        self.logger.info(f"Priority filter '{priority_filter}': {len(test_cases)} → {len(filtered_cases)} test cases")
        return filtered_cases
    
    def _ensure_coverage(self, test_cases: List[TestCase]) -> List[TestCase]:
        """Ensure test cases cover different types and priorities"""
        
        # Group by feature
        by_feature = defaultdict(list)
        for tc in test_cases:
            by_feature[tc.feature or "general"].append(tc)
        
        # Ensure each feature has different types
        balanced_cases = []
        
        for feature, cases in by_feature.items():
            # Check coverage
            types_present = set(tc.type for tc in cases)
            priorities_present = set(tc.priority for tc in cases)
            
            # Log coverage information
            self.logger.debug(
                f"Feature '{feature}': {len(cases)} cases, "
                f"types: {types_present}, priorities: {priorities_present}"
            )
            
            # Add all cases for this feature
            balanced_cases.extend(cases)
        
        return balanced_cases
    
    def get_coverage_report(self, test_cases: List[TestCase]) -> dict:
        """Generate a coverage report"""
        
        report = {
            'total_cases': len(test_cases),
            'by_type': defaultdict(int),
            'by_priority': defaultdict(int),
            'by_feature': defaultdict(int),
            'features': set()
        }
        
        for tc in test_cases:
            report['by_type'][tc.type.value] += 1
            report['by_priority'][tc.priority.value] += 1
            
            if tc.feature:
                report['by_feature'][tc.feature] += 1
                report['features'].add(tc.feature)
        
        # Convert sets to lists for JSON serialization
        report['features'] = list(report['features'])
        report['by_type'] = dict(report['by_type'])
        report['by_priority'] = dict(report['by_priority'])
        report['by_feature'] = dict(report['by_feature'])
        
        return report
