import traceback
from common.logger import Logger
from pyexcelerate import Workbook, Style, Font, Fill, Color

class PyExcelerate():

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)

    def get_workbook(self):
        return Workbook()

    def convert_to_excel(self, workbook_or_filename, df, sheet_name='Sheet1', origin=(1,1), columns=True, index=False):
        """Write DataFrame to excel file using pyexelerate library."""
        try:
            if not isinstance(workbook_or_filename, Workbook):
                location = workbook_or_filename
                workbook_or_filename = Workbook()
            else:
                location = None

            worksheet = workbook_or_filename.new_sheet(sheet_name)

            # Account for space needed for index and column headers
            column_offset = 0
            row_offset = 0

            if index:
                index = df.index.tolist()
                ro = origin[0] + row_offset
                co = origin[1] + column_offset
                worksheet.range((ro, co), (ro + 1, co)).value = [['Index']]
                worksheet.range((ro + 1, co), (ro + 1 + len(index), co)).value = list(map(lambda x: [x], index))
                column_offset += 1
            if columns:
                columns = df.columns.tolist()
                for i in range(len(columns)):
                    worksheet.set_cell_style(1, i + 1, Style(font=Font(bold=True), fill=Fill(background=Color(132, 197, 250))))
                ro = origin[0] + row_offset
                co = origin[1] + column_offset
                worksheet.range((ro, co), (ro, co + len(columns))).value = [columns]
                row_offset += 1

            # Write the data
            row_num = df.shape[0]
            col_num = df.shape[1]
            ro = origin[0] + row_offset
            co = origin[1] + column_offset
            worksheet.range((ro, co), (ro + row_num,co + col_num)).value = df.values.tolist()

            if location:
                workbook_or_filename.save(location)
        except Exception as e:
            self.logger.error("Error in convert_to_excel: {0}\n{1}".format(traceback.format_exc(), e))
