import csv, os

DATA_DIR="data"
STUDENT_FILE=os.path.join(DATA_DIR,"students.csv")
ATTENDANCE_FILE=os.path.join(DATA_DIR,"attendance.csv")
FIELDS=["roll_number","name","department"]

class Student:
    def __init__(self,roll_number,name,department,marks=None):
        roll_number=str(roll_number).strip()
        if not roll_number: raise ValueError("Roll number is required.")
        self.roll_number=roll_number
        self.name=str(name).strip()
        self.department=str(department).strip()
        self.marks=dict(marks or {})
        for subject,score in self.marks.items():
            self.set_mark(subject,score)
    def set_mark(self,subject,score):
        score=float(score)
        if not subject.strip(): raise ValueError("Subject name required.")
        if not 0<=score<=100: raise ValueError("Marks must be 0-100.")
        self.marks[subject]=score
    def average(self):
        return sum(self.marks.values())/len(self.marks) if self.marks else 0.0
    def grade(self):
        a=self.average()
        if a>=90:return "A"
        if a>=80:return "B"
        if a>=70:return "C"
        if a>=60:return "D"
        return "F"
    def report(self):
        return {"roll_number":self.roll_number,"name":self.name,"department":self.department,
                "marks":dict(self.marks),"average":self.average(),"grade":self.grade()}
    def to_row(self):
        return {"roll_number":self.roll_number,"name":self.name,"department":self.department,
                "marks": "|".join(f"{k}:{v}" for k,v in self.marks.items())}

class Attendance:
    def __init__(self): self.records={}
    def record(self,roll_number,total,attended):
        total=int(total);attended=int(attended)
        if total<0 or attended<0 or attended>total: raise ValueError("Require 0 <= attended <= total.")
        self.records[str(roll_number)]=(total,attended)
    def percentage(self,roll_number):
        total,attended=self.records.get(str(roll_number),(0,0))
        return 100*attended/total if total else 0.0

class AcademicSystem:
    def __init__(self):
        self.students={}; self.attendance=Attendance(); self.load()
    def add_student(self,student):
        if student.roll_number in self.students: raise ValueError("Roll number already exists.")
        self.students[student.roll_number]=student
    def search_student(self,roll):
        return self.students.get(str(roll))
    def update_student(self,roll,name=None,department=None):
        s=self.search_student(roll)
        if not s: raise KeyError("Student not found.")
        if name is not None and name.strip():s.name=name.strip()
        if department is not None and department.strip():s.department=department.strip()
    def delete_student(self,roll):
        if roll not in self.students: raise KeyError("Student not found.")
        del self.students[roll]; self.attendance.records.pop(roll,None)
    def save(self):
        os.makedirs(DATA_DIR,exist_ok=True)
        with open(STUDENT_FILE,"w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=FIELDS+["marks"]);w.writeheader()
            for s in self.students.values():w.writerow(s.to_row())
        with open(ATTENDANCE_FILE,"w",newline="",encoding="utf-8") as f:
            w=csv.writer(f);w.writerow(["roll_number","total","attended"])
            for roll,(total,attended) in self.attendance.records.items():w.writerow([roll,total,attended])
    def load(self):
        os.makedirs(DATA_DIR,exist_ok=True)
        try:
            with open(STUDENT_FILE,newline="",encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    marks={}
                    for pair in row.get("marks","").split("|"):
                        if pair and ":" in pair:
                            subject,score=pair.rsplit(":",1);marks[subject]=float(score)
                    try:self.students[row["roll_number"]]=Student(row["roll_number"],row["name"],row["department"],marks)
                    except (ValueError,KeyError): print("Skipped invalid student row.")
        except FileNotFoundError: pass
        try:
            with open(ATTENDANCE_FILE,newline="",encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    self.attendance.record(row["roll_number"],row["total"],row["attended"])
        except FileNotFoundError: pass
    def report_all(self):
        for s in sorted(self.students.values(),key=lambda x:x.roll_number):
            r=s.report();print(f"{r['roll_number']} | {r['name']} | {r['department']} | Marks={r['marks']} | Avg={r['average']:.2f} | Grade={r['grade']} | Attendance={self.attendance.percentage(r['roll_number']):.1f}%")

def input_marks():
    marks={}
    while True:
        subject=input("Subject (blank to finish): ").strip()
        if not subject:break
        score=float(input("Marks (0-100): "))
        if not 0<=score<=100:raise ValueError("Marks must be 0-100.")
        marks[subject]=score
    return marks

def main():
    system=AcademicSystem()
    while True:
        print("\nOOP STUDENT ACADEMIC SYSTEM\n1 Add 2 Search 3 Update 4 Delete 5 Marks 6 Attendance 7 Reports 8 Save 9 Exit")
        c=input("Choice: ").strip()
        try:
            if c=="1":
                s=Student(input("Roll: "),input("Name: "),input("Department: "),input_marks())
                system.add_student(s);system.save();print("Added.")
            elif c=="2":
                s=system.search_student(input("Roll: "))
                print(s.report() if s else "Student not found.")
            elif c=="3":
                system.update_student(input("Roll: "),input("New name (blank unchanged): "),input("New department (blank unchanged): "))
                system.save();print("Updated.")
            elif c=="4":
                system.delete_student(input("Roll: ").strip());system.save();print("Deleted.")
            elif c=="5":
                s=system.search_student(input("Roll: ").strip())
                if not s:print("Student not found.")
                else:
                    subject=input("Subject: ").strip();score=float(input("Marks: "))
                    s.set_mark(subject,score);system.save();print("Marks updated.")
            elif c=="6":
                roll=input("Roll: ").strip()
                if not system.search_student(roll):print("Student not found.")
                else:
                    total=int(input("Total classes: "));attended=int(input("Attended: "))
                    system.attendance.record(roll,total,attended);system.save()
                    print(f"Attendance: {system.attendance.percentage(roll):.1f}%")
            elif c=="7":system.report_all()
            elif c=="8":system.save();print("Saved.")
            elif c=="9":system.save();print("Saved. Bye.");break
            else:print("Invalid choice.")
        except (ValueError,KeyError,OSError) as e:print("Error:",e)

if __name__=="__main__":main()