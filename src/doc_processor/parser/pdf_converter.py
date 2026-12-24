import os
import sys
import subprocess
import shutil
import platform
import tempfile
from pathlib import Path

sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), "../.."))

from src.common import logger

class OfficeConverter:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def convert_to_pdf(self):
        if self.file_path is None or not os.path.exists(self.file_path):
            raise Exception(f"file_path {self.file_path} not exist")

        system = platform.system()
        if system == 'Windows':
            return self._convert_windows()
        else:
            return self._convert_libreoffice()

    def _convert_windows(self):
        try:
            import win32com.client
            import pythoncom
        except ImportError:
            raise Exception("win32com not found. Please run 'pip install pywin32'")

        file_path = os.path.abspath(self.file_path)
        ext = os.path.splitext(file_path)[1].lower()
        
        output_dir = os.path.dirname(file_path)
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        pdf_path = os.path.join(output_dir, f"{base_name}.pdf")

        # Check if PDF already exists and remove it to ensure fresh conversion
        if os.path.exists(pdf_path):
             try:
                 os.remove(pdf_path)
             except OSError as e:
                 logger.warning(f"Could not remove existing PDF: {pdf_path} - {e}")

        pythoncom.CoInitialize()
        try:
            if ext in ['.doc', '.docx', '.rtf', '.txt']:
                return self._convert_word_windows(file_path, pdf_path)
            elif ext in ['.xls', '.xlsx', '.csv']:
                return self._convert_excel_windows(file_path, pdf_path)
            elif ext in ['.ppt', '.pptx']:
                return self._convert_ppt_windows(file_path, pdf_path)
            else:
                logger.warning(f"Unknown extension {ext}, trying Word for conversion.")
                return self._convert_word_windows(file_path, pdf_path)
        finally:
            pythoncom.CoUninitialize()

    def _convert_word_windows(self, file_path, pdf_path):
        import win32com.client
        word = None
        doc = None
        try:
            # Try to connect to an existing instance first to save time
            try:
                word = win32com.client.GetActiveObject("Word.Application")
                keep_open = True
            except:
                word = win32com.client.DispatchEx("Word.Application")
                keep_open = False
                word.Visible = False
                word.DisplayAlerts = False
            
            doc = word.Documents.Open(file_path, ReadOnly=True, Visible=False)
            
            # 17 is wdFormatPDF
            doc.SaveAs(pdf_path, FileFormat=17)
            
            logger.info(f"Converted {file_path} to {pdf_path} using Word")
            return pdf_path
        except Exception as e:
            logger.error(f"Windows Word conversion failed: {e}")
            raise e
        finally:
            if doc:
                try:
                    doc.Close(SaveChanges=0) # wdDoNotSaveChanges
                except:
                    pass
            if word and not keep_open:
                try:
                    word.Quit()
                except:
                    pass

    def _convert_excel_windows(self, file_path, pdf_path):
        import win32com.client
        excel = None
        wb = None
        try:
            try:
                excel = win32com.client.GetActiveObject("Excel.Application")
                keep_open = True
            except:
                excel = win32com.client.DispatchEx("Excel.Application")
                keep_open = False
                excel.Visible = False
                excel.DisplayAlerts = False
            
            wb = excel.Workbooks.Open(file_path, ReadOnly=True)
            # 0 is xlTypePDF
            wb.ExportAsFixedFormat(0, pdf_path)
            
            logger.info(f"Converted {file_path} to {pdf_path} using Excel")
            return pdf_path
        except Exception as e:
            logger.error(f"Windows Excel conversion failed: {e}")
            raise e
        finally:
            if wb:
                try:
                    wb.Close(SaveChanges=False)
                except:
                    pass
            if excel and not keep_open:
                try:
                    excel.Quit()
                except:
                    pass

    def _convert_ppt_windows(self, file_path, pdf_path):
        import win32com.client
        ppt = None
        presentation = None
        try:
            try:
                ppt = win32com.client.GetActiveObject("PowerPoint.Application")
                keep_open = True
            except:
                ppt = win32com.client.DispatchEx("PowerPoint.Application")
                keep_open = False
                # PowerPoint often needs to be visible to work properly with exports
                # But we can try setting it minimized if created new
                try:
                    ppt.Visible = 1
                except:
                    pass

            presentation = ppt.Presentations.Open(file_path, WithWindow=False, ReadOnly=True)
            # 32 is ppSaveAsPDF
            presentation.SaveAs(pdf_path, 32)
            
            logger.info(f"Converted {file_path} to {pdf_path} using PowerPoint")
            return pdf_path
        except Exception as e:
            logger.error(f"Windows PowerPoint conversion failed: {e}")
            raise e
        finally:
            if presentation:
                try:
                    presentation.Close()
                except:
                    pass
            if ppt and not keep_open:
                try:
                    ppt.Quit()
                except:
                    pass

    def _get_libreoffice_command(self):
        if platform.system() == 'Windows':
            # Fallback path logic if ever needed on Windows (though strict exclusion requested)
            if shutil.which('soffice'):
                return 'soffice'
            if shutil.which('libreoffice'):
                return 'libreoffice'
            common_paths = [
                r"C:\Program Files\LibreOffice\program\soffice.exe",
                r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
            ]
            for path in common_paths:
                if os.path.exists(path):
                    return path
            return None
        else:
            # Linux/Mac
            if shutil.which('libreoffice'):
                return 'libreoffice'
            if shutil.which('soffice'):
                return 'soffice'
            # Mac specific typical paths
            if platform.system() == 'Darwin':
                 mac_paths = [
                     "/Applications/LibreOffice.app/Contents/MacOS/soffice"
                 ]
                 for path in mac_paths:
                     if os.path.exists(path):
                         return path
                         
        return 'libreoffice' # Default fallback

    def _convert_libreoffice(self):
        output_dir = os.path.dirname(self.file_path)
        
        command = self._get_libreoffice_command()
        if not command:
             command = 'soffice' 

        # Use temporary user directory to avoid lock issues
        with tempfile.TemporaryDirectory() as temp_user_dir:
            if platform.system() == 'Windows':
                 user_installation_url = Path(temp_user_dir).as_uri()
                 env_arg = f'-env:UserInstallation={user_installation_url}'
            else:
                 user_installation_url = Path(temp_user_dir).as_uri()
                 env_arg = f'-env:UserInstallation={user_installation_url}'

            subprocess_args = [
                command,
                env_arg,
                '--headless',
                '--invisible',
                '--nocrashreport',
                '--nodefault',
                '--nofirststartwizard',
                '--nologo',
                '--norestore',
                '--convert-to', 'pdf',
                '--outdir', output_dir,
                self.file_path
            ]
            
            try:
                logger.debug(f"LibreOfficeConverter subprocess args: {subprocess_args}")
                # Increased timeout
                result = subprocess.run(subprocess_args, capture_output=True, text=True, timeout=300)
                logger.debug(f"LibreOfficeConverter stdout: {result.stdout}")
                logger.debug(f"LibreOfficeConverter stderr: {result.stderr}")
                if result.returncode != 0:
                    raise Exception(f"LibreOfficeConverter failed: {result.stderr}")
            except subprocess.TimeoutExpired:
                 raise Exception("LibreOffice conversion timed out")
            except FileNotFoundError:
                 raise Exception("LibreOffice not found. Please ensure LibreOffice is installed and added to PATH (or in default C:\\Program Files\\LibreOffice).")

        base_name = os.path.splitext(os.path.basename(self.file_path))[0]
        pdf_path = os.path.join(output_dir, f"{base_name}.pdf")
        if not os.path.exists(pdf_path):
            raise Exception(f"LibreOfficeConverter output pdf {pdf_path} not exist")
        
        return pdf_path

# Backward compatibility alias
LibreOfficeConverter = OfficeConverter

def test_conversion():
    test_files = [
        "test/test_dataset/documents/伊犁旅游景点介绍.doc",
    ]
    for file in test_files:
        try:
            converter = OfficeConverter(file)
            pdf_path = converter.convert_to_pdf()
            logger.info(f"Converted {file} to {pdf_path}")
        except Exception as e:
            logger.error(f"Failed to convert {file}: {e}") 

if __name__ == "__main__":
    test_conversion()
