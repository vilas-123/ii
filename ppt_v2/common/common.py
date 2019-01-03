from pptx import Presentation
class Common(object):

    def __init__(self):       
        self.theme_ppt ='ppt_v2/ppt_template/default.pptx'

    def slide_shapes(self, layout, prs):
        slide_layout = prs.slide_layouts[layout]
        slide = prs.slides.add_slide(slide_layout)
        shapes = slide.shapes
        return (slide, shapes)

    def topic(self, prs_path, company_name, save_ppt_path):
        prs = Presentation(prs_path)
        data = company_name
        slides, shapes = self.slide_shapes(0, prs)
        shapes.title.text = data.title()
        prs.save(save_ppt_path)
        return save_ppt_path
    
    def deleteSlide(self,prs_path, index): 
        prs = Presentation(prs_path)
        rId = prs.slides._sldIdLst[index].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[index]
        prs.save(prs_path)