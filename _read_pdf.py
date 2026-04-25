import sys, os
sys.stdout.reconfigure(encoding='utf-8')
from PyPDF2 import PdfReader

base = r'C:\Users\pc\Desktop\IDPS\IDPS FI\IDPS00'

# PDF 1
p1 = os.path.join(base, 'Developing_a_real_time_IDPS_using_Snort_with_Machine_Learning (2).pdf')
out1 = os.path.join(base, '_pdf1_out.txt')

r1 = PdfReader(p1)
with open(out1, 'w', encoding='utf-8') as f:
    f.write(f"FILE: {os.path.basename(p1)}\nPAGES: {len(r1.pages)}\n\n")
    for i, page in enumerate(r1.pages):
        f.write(f"=== PAGE {i+1} ===\n")
        f.write(page.extract_text() or '[NO TEXT]')
        f.write("\n\n")

# PDF 2 - find Arabic filename
for fname in os.listdir(base):
    if fname.endswith('.pdf') and 'دليل' in fname or '2025-2026' in fname:
        p2 = os.path.join(base, fname)
        out2 = os.path.join(base, '_pdf2_out.txt')
        r2 = PdfReader(p2)
        with open(out2, 'w', encoding='utf-8') as f:
            f.write(f"FILE: {fname}\nPAGES: {len(r2.pages)}\n\n")
            for i, page in enumerate(r2.pages):
                f.write(f"=== PAGE {i+1} ===\n")
                f.write(page.extract_text() or '[NO TEXT]')
                f.write("\n\n")
        break

print("DONE")
