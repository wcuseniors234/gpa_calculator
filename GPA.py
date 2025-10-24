import tkinter as tk
from tkinter import messagebox, ttk
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import os
import datetime
import glob

# ======= Функции =======

def find_russian_font():
    # ищем системный шрифт, поддерживающий кириллицу
    font_paths = glob.glob("C:/Windows/Fonts/*.ttf")
    candidates = ["arial", "times", "calibri", "verdana"]
    for f in font_paths:
        fname = os.path.basename(f).lower()
        for c in candidates:
            if c in fname:
                return f
    return None

def get_grade(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    elif score >= 51:
        return "E"
    else:
        return "F"

def generate_pdf(results, gpa, avg_grade, status):
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    filename = os.path.join(desktop, "Transcript.pdf")

    font_path = find_russian_font()
    if font_path:
        pdfmetrics.registerFont(TTFont("MyFont", font_path))
    else:
        messagebox.showwarning("Шрифт", "Системный русский шрифт не найден. Будет использован дефолтный.")
        font_path = None

    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Russian", fontName="MyFont" if font_path else "Helvetica", fontSize=12))
    elements = []

    elements.append(Paragraph("🎓 Транскрипт студента", styles["Russian"]))
    elements.append(Spacer(1, 12))
    today = datetime.date.today().strftime("%d.%m.%Y")
    elements.append(Paragraph(f"Дата создания: {today}", styles["Russian"]))
    elements.append(Spacer(1, 12))

    data = [["Предмет", "Семестр", "Экзамен", "Финал", "Оценка", "Статус"]]
    for r in results:
        data.append(list(r))

    table = Table(data, colWidths=[100, 70, 70, 60, 60, 120])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0078D7")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.8, colors.black),
        ("FONTNAME", (0, 0), (-1, -1), "MyFont" if font_path else "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 20))

    elements.append(Paragraph(f"<b>Средний балл GPA:</b> {gpa:.2f} ({avg_grade})", styles["Russian"]))
    elements.append(Paragraph(f"<b>Статус:</b> {status}", styles["Russian"]))

    doc.build(elements)
    messagebox.showinfo("PDF создан", f"Транскрипт успешно сохранён на рабочем столе:\n{filename}")

def calculate_gpa():
    total_points = 0
    passed = True
    results = []

    for i in range(5):
        lesson = lesson_entries[i].get().strip()
        sem = semester_entries[i].get()
        exam = exam_entries[i].get()

        if not lesson or not sem or not exam:
            messagebox.showwarning("Ошибка", f"Заполните все поля для предмета {i + 1}")
            return

        try:
            sem = float(sem)
            exam = float(exam)
        except ValueError:
            messagebox.showerror("Ошибка", "Введите числовые значения!")
            return

        if sem < 0 or sem > 50 or exam < 0 or exam > 50:
            messagebox.showerror("Ошибка", "Баллы должны быть в диапазоне 0–50!")
            return

        if exam < 17:
            final_score = sem + exam
            grade = "F"
            status = "Срез (меньше 17 на экзамене)"
            passed = False
        else:
            final_score = sem + exam
            grade = get_grade(final_score)
            status = "Пройден" if final_score >= 51 else "Срез"
            if final_score < 51:
                passed = False

        results.append((lesson, sem, exam, final_score, grade, status))
        total_points += final_score

    for row in tree.get_children():
        tree.delete(row)
    for r in results:
        tree.insert("", "end", values=r)

    avg_gpa = total_points / 5
    avg_grade = get_grade(avg_gpa)

    gpa_label.config(text=f"GPA: {avg_gpa:.2f} ({avg_grade})")

    if passed:
        status_text = "✅ Ученик не срезался"
        status_label.config(text=status_text, fg="green")
    else:
        status_text = "❌ Ученик срезался"
        status_label.config(text=status_text, fg="red")

    generate_pdf(results, avg_gpa, avg_grade, status_text)

# ======= GUI =======
root = tk.Tk()
root.title("🎓 GPA Калькулятор")
root.geometry("850x600")
root.resizable(False, False)
root.configure(bg="#f5f5f5")

header = tk.Label(root, text="GPA Калькулятор (5 предметов)", font=("Arial", 18, "bold"), bg="#f5f5f5", fg="#333")
header.pack(pady=10)

frame = tk.Frame(root, bg="#f5f5f5")
frame.pack()

lesson_entries = []
semester_entries = []
exam_entries = []

headers = ["Предмет", "Средний балл за семестр (0–50)", "Баллы за экзамен (0–50)"]
for col, text in enumerate(headers):
    tk.Label(frame, text=text, bg="#f5f5f5", fg="#222", font=("Arial", 10, "bold"), width=30).grid(row=0, column=col)

for i in range(5):
    lesson = tk.Entry(frame, width=30)
    sem = tk.Entry(frame, width=30)
    exam = tk.Entry(frame, width=30)
    lesson.grid(row=i + 1, column=0, padx=5, pady=5)
    sem.grid(row=i + 1, column=1, padx=5, pady=5)
    exam.grid(row=i + 1, column=2, padx=5, pady=5)
    lesson_entries.append(lesson)
    semester_entries.append(sem)
    exam_entries.append(exam)

calc_btn = tk.Button(root, text="Рассчитать GPA и создать PDF", font=("Arial", 12, "bold"),
                     bg="#0078D7", fg="white", width=25, command=calculate_gpa)
calc_btn.pack(pady=15)

columns = ("Предмет", "Семестр", "Экзамен", "Финал", "Оценка", "Статус")
tree = ttk.Treeview(root, columns=columns, show="headings", height=7)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=130, anchor="center")
tree.pack(pady=10)

gpa_label = tk.Label(root, text="GPA: -", font=("Arial", 14, "bold"), bg="#f5f5f5", fg="#000")
gpa_label.pack(pady=5)

status_label = tk.Label(root, text="", font=("Arial", 13, "bold"), bg="#f5f5f5")
status_label.pack()

root.mainloop()
