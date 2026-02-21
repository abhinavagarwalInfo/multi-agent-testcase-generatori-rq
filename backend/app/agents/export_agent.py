"""
Export Agent - Handles export of test cases to Excel/CSV formats
"""
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List
import json

from app.agents.base import BaseAgent
from app.models.schemas import AgentContext, TestCase, ExportFormat
from app.core.config import settings


class ExportAgent(BaseAgent):
    """Agent responsible for exporting test cases"""
    
    def __init__(self):
        super().__init__("ExportAgent")
    
    async def execute(self, context: AgentContext) -> AgentContext:
        """This method is not used for export - use export_to_file instead"""
        return context
    
    async def export_to_file(
        self,
        test_cases: List[TestCase],
        session_id: str,
        export_format: ExportFormat = ExportFormat.EXCEL,
        include_metadata: bool = True
    ) -> str:
        """
        Export test cases to file
        
        Args:
            test_cases: List of test cases to export
            session_id: Session identifier
            export_format: Format to export (excel or csv)
            include_metadata: Whether to include metadata sheet
            
        Returns:
            Path to exported file
        """
        
        if not test_cases:
            raise ValueError("No test cases to export")
        
        # Convert test cases to DataFrame
        df = self._test_cases_to_dataframe(test_cases)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_cases_{session_id}_{timestamp}"
        
        if export_format == ExportFormat.EXCEL:
            file_path = await self._export_excel(
                df, filename, test_cases, include_metadata
            )
        else:  # CSV
            file_path = await self._export_csv(df, filename)
        
        self.logger.info(f"Exported {len(test_cases)} test cases to {file_path}")
        
        return file_path
    
    def _test_cases_to_dataframe(self, test_cases: List[TestCase]) -> pd.DataFrame:
        """Convert test cases to pandas DataFrame"""
        
        data = []
        
        for tc in test_cases:
            # Convert steps to numbered string
            steps_str = "\n".join([f"{i+1}. {step}" for i, step in enumerate(tc.steps)])
            
            # Convert test data to string
            test_data_str = "\n".join([f"{k}: {v}" for k, v in tc.test_data.items()])
            
            # Convert lists to strings
            preconditions_str = "\n".join(tc.preconditions) if tc.preconditions else ""
            postconditions_str = "\n".join(tc.postconditions) if tc.postconditions else ""
            tags_str = ", ".join(tc.tags) if tc.tags else ""
            
            row = {
                'Test Case ID': tc.test_case_id,
                'Description': tc.description,
                'Feature': tc.feature or "",
                'Module': tc.module or "",
                'Type': tc.type.value,
                'Priority': tc.priority.value,
                'Preconditions': preconditions_str,
                'Steps': steps_str,
                'Test Data': test_data_str,
                'Expected Output': tc.expected_output,
                'Postconditions': postconditions_str,
                'Tags': tags_str,
            }
            
            data.append(row)
        
        df = pd.DataFrame(data)
        
        # Reorder columns
        column_order = [
            'Test Case ID',
            'Description',
            'Feature',
            'Module',
            'Priority',
            'Type',
            'Preconditions',
            'Steps',
            'Test Data',
            'Expected Output',
            'Postconditions',
            'Tags'
        ]
        
        df = df[column_order]
        
        return df
    
    async def _export_excel(
        self,
        df: pd.DataFrame,
        filename: str,
        test_cases: List[TestCase],
        include_metadata: bool
    ) -> str:
        """Export to Excel with formatting"""
        
        file_path = Path(settings.EXPORT_DIR) / f"{filename}.xlsx"
        
        # Create Excel writer
        with pd.ExcelWriter(file_path, engine='xlsxwriter') as writer:
            # Write test cases sheet
            df.to_excel(writer, sheet_name='Test Cases', index=False)
            
            # Get workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Test Cases']
            
            # Add formatting
            header_format = workbook.add_format({
                'bold': True,
                'bg_color': '#4472C4',
                'font_color': 'white',
                'border': 1,
                'align': 'center',
                'valign': 'vcenter'
            })
            
            cell_format = workbook.add_format({
                'text_wrap': True,
                'valign': 'top',
                'border': 1
            })
            
            priority_formats = {
                'HIGH': workbook.add_format({
                    'bg_color': '#FF6B6B',
                    'font_color': 'white',
                    'bold': True,
                    'align': 'center',
                    'border': 1
                }),
                'MEDIUM': workbook.add_format({
                    'bg_color': '#FFD93D',
                    'align': 'center',
                    'border': 1
                }),
                'LOW': workbook.add_format({
                    'bg_color': '#95E1D3',
                    'align': 'center',
                    'border': 1
                })
            }
            
            # Format header row
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)
            
            # Set column widths
            column_widths = {
                'Test Case ID': 15,
                'Description': 35,
                'Feature': 20,
                'Module': 15,
                'Priority': 10,
                'Type': 12,
                'Preconditions': 30,
                'Steps': 40,
                'Test Data': 25,
                'Expected Output': 35,
                'Postconditions': 30,
                'Tags': 20
            }
            
            for idx, col in enumerate(df.columns):
                worksheet.set_column(idx, idx, column_widths.get(col, 15))
            
            # Apply conditional formatting for priority
            priority_col = df.columns.get_loc('Priority')
            for row_num in range(1, len(df) + 1):
                priority_value = df.iloc[row_num - 1]['Priority']
                if priority_value in priority_formats:
                    worksheet.write(
                        row_num, priority_col, 
                        priority_value, 
                        priority_formats[priority_value]
                    )
            
            # Add metadata sheet if requested
            if include_metadata:
                self._add_metadata_sheet(writer, test_cases)
            
            # Add summary sheet
            self._add_summary_sheet(writer, test_cases)
        
        return str(file_path)
    
    async def _export_csv(self, df: pd.DataFrame, filename: str) -> str:
        """Export to CSV"""
        
        file_path = Path(settings.EXPORT_DIR) / f"{filename}.csv"
        df.to_csv(file_path, index=False, encoding='utf-8')
        
        return str(file_path)
    
    def _add_metadata_sheet(self, writer, test_cases: List[TestCase]):
        """Add metadata sheet to Excel"""
        
        metadata = {
            'Metric': [
                'Total Test Cases',
                'Positive Test Cases',
                'Negative Test Cases',
                'Corner/Edge Cases',
                'High Priority Cases',
                'Medium Priority Cases',
                'Low Priority Cases',
                'Unique Features',
                'Export Date'
            ],
            'Value': [
                len(test_cases),
                len([tc for tc in test_cases if 'POSITIVE' in tc.type.value]),
                len([tc for tc in test_cases if 'NEGATIVE' in tc.type.value]),
                len([tc for tc in test_cases if 'CORNER' in tc.type.value or 'EDGE' in tc.type.value]),
                len([tc for tc in test_cases if tc.priority.value == 'HIGH']),
                len([tc for tc in test_cases if tc.priority.value == 'MEDIUM']),
                len([tc for tc in test_cases if tc.priority.value == 'LOW']),
                len(set(tc.feature for tc in test_cases if tc.feature)),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ]
        }
        
        df_metadata = pd.DataFrame(metadata)
        df_metadata.to_excel(writer, sheet_name='Metadata', index=False)
        
        # Format metadata sheet
        workbook = writer.book
        worksheet = writer.sheets['Metadata']
        
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1
        })
        
        for col_num, value in enumerate(df_metadata.columns.values):
            worksheet.write(0, col_num, value, header_format)
        
        worksheet.set_column(0, 0, 25)
        worksheet.set_column(1, 1, 20)
    
    def _add_summary_sheet(self, writer, test_cases: List[TestCase]):
        """Add summary sheet with statistics"""
        
        # Group by feature
        feature_summary = {}
        for tc in test_cases:
            feature = tc.feature or "Unspecified"
            if feature not in feature_summary:
                feature_summary[feature] = {
                    'total': 0,
                    'positive': 0,
                    'negative': 0,
                    'corner': 0,
                    'high': 0,
                    'medium': 0,
                    'low': 0
                }
            
            feature_summary[feature]['total'] += 1
            
            if 'POSITIVE' in tc.type.value:
                feature_summary[feature]['positive'] += 1
            elif 'NEGATIVE' in tc.type.value:
                feature_summary[feature]['negative'] += 1
            elif 'CORNER' in tc.type.value or 'EDGE' in tc.type.value:
                feature_summary[feature]['corner'] += 1
            
            if tc.priority.value == 'HIGH':
                feature_summary[feature]['high'] += 1
            elif tc.priority.value == 'MEDIUM':
                feature_summary[feature]['medium'] += 1
            else:
                feature_summary[feature]['low'] += 1
        
        # Create DataFrame
        summary_data = []
        for feature, stats in feature_summary.items():
            summary_data.append({
                'Feature': feature,
                'Total': stats['total'],
                'Positive': stats['positive'],
                'Negative': stats['negative'],
                'Corner/Edge': stats['corner'],
                'High Priority': stats['high'],
                'Medium Priority': stats['medium'],
                'Low Priority': stats['low']
            })
        
        df_summary = pd.DataFrame(summary_data)
        df_summary.to_excel(writer, sheet_name='Summary', index=False)
        
        # Format summary sheet
        workbook = writer.book
        worksheet = writer.sheets['Summary']
        
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center'
        })
        
        for col_num, value in enumerate(df_summary.columns.values):
            worksheet.write(0, col_num, value, header_format)
        
        worksheet.set_column(0, 0, 30)
        for i in range(1, len(df_summary.columns)):
            worksheet.set_column(i, i, 12)
