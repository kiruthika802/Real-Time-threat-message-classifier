import pandas as pd, os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def generate_pdf(report_path='reports/spam_report.pdf'):
    logs = 'logs/message_log.csv'
    if not os.path.exists(logs):
        print('No logs to report.')
        return
    df = pd.read_csv(logs)
    c = canvas.Canvas(report_path, pagesize=A4)
    c.setFont('Helvetica', 12)
    c.drawString(50, 800, 'Teleshield v3 Spam Report')
    c.drawString(50, 780, f'Total logged messages: {len(df)}')
    top = df['username'].value_counts().head(10).to_dict() if 'username' in df.columns else {}
    y = 740
    for k,v in top.items():
        c.drawString(50, y, f'{k}: {v} flagged messages')
        y -= 20
    c.save()
    print('Report saved to', report_path)

if __name__ == '__main__':
    generate_pdf()
