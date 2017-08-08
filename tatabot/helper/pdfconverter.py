import os

def pptx_to_pdf(input_file):
   os.system("unoconv --listener &")
   os.system('unoconv -nf pdf "'+ input_file + '"')
   # os.system('libreoffice --headless --convert-to pdf *.ppt')
  
if __name__ == '__main__':
   pptx_to_pdf("../../tata/web/docs/All/1495783048665.pptx")
