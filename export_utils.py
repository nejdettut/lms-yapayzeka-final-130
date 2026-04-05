import io
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def generate_word_document(title: str, markdown_content: str) -> io.BytesIO:
    """
    Markdown/düz metni MS Word (DOCX) belgesine dönüştürüp RAM'de tutar (io.BytesIO).
    """
    doc = Document()
    
    # Başlık stili
    baslik = doc.add_heading(title, level=1)
    baslik.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # İçeriği satır satır işleyerek Markdown'dan Word'e taşıyoruz
    lines = markdown_content.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            doc.add_paragraph()  # Boş satır bırak
            continue
            
        # Başlıklar
        if line.startswith('### '):
            doc.add_heading(line.replace('### ', ''), level=3)
        elif line.startswith('## '):
            doc.add_heading(line.replace('## ', ''), level=2)
        elif line.startswith('# '):
            doc.add_heading(line.replace('# ', ''), level=1)
        # Liste öğeleri
        elif line.startswith('- ') or line.startswith('* '):
            doc.add_paragraph(line[2:], style='List Bullet')
        else:
            # Normal paragraf
            p = doc.add_paragraph()
            
            # Kalın metinleri (bold) algılayıp ayıkla (**text**)
            parts = line.split('**')
            for i, part in enumerate(parts):
                run = p.add_run(part)
                # ** arası eşleşen kısımları bold yap
                if i % 2 != 0:
                    run.bold = True
                    
    # Bellek üzerinden kaydet
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    return buffer
