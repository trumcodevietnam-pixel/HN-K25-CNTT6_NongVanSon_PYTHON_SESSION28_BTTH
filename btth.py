""" Phân tích và thiết kế giải pháp (Design Document)
1. SƠ ĐỒ KẾ THỪA
- BaseEmployee: Lớp trừu tượng chứa thông tin chung của nhân sự.
- Lecturer: Quản lý giảng viên và số ca dạy.
- AdmissionStaff: Quản lý doanh số tuyển sinh.
- HybridManager: Kế thừa từ Lecturer và AdmissionStaff, vừa giảng dạy vừa quản lý tuyển sinh.

2. MRO (METHOD RESOLUTION ORDER)
HybridManager kế thừa đa lớp:
class HybridManager(Lecturer, AdmissionStaff)
Thứ tự tìm kiếm phương thức:
HybridManager
→ Lecturer
→ AdmissionStaff
→ BaseEmployee
→ ABC
→ object
Python sử dụng MRO để xử lý xung đột thuộc tính
và xác định chính xác phương thức cần thực thi.

3. DUCK TYPING
Hàm execute_payroll() không quan tâm đối tượng
thuộc lớp nào, chỉ cần có phương thức:
transfer_salary(employee, amount)
Ví dụ:
- VietcombankCorporateService
- TechcombankCorporateService
- MomoPayrollService

Nếu lớp mới có transfer_salary() thì hệ thống
có thể sử dụng ngay mà không cần sửa code của
BaseEmployee, Lecturer, AdmissionStaff hoặc
HybridManager.

=> Giúp hệ thống dễ mở rộng, dễ bảo trì và
tuân thủ nguyên lý Open/Closed Principle (OCP)."""
from abc import ABC, abstractmethod

class BaseEmployee(ABC):
    company_name = "Rikkei Education"
    base_salary_rate = 3000000

    def __init__(self, emp_code, full_name, **kwargs):
        self.emp_code = emp_code
        self.full_name = full_name
        self.__working_hours = 0

    @property
    def working_hours(self):
        return self.__working_hours

    @property
    def full_name(self):
        return self._full_name

    @full_name.setter
    def full_name(self, value):
        self._full_name = " ".join(value.strip().split()).upper()

    def add_hours(self, hours):
        if hours <= 0:
            raise ValueError("Số liệu cập nhật hiệu suất không được nhỏ hơn hoặc bằng 0")
        self.__working_hours += hours

    def __add__(self, other):
        if not isinstance(other, BaseEmployee):
            return NotImplemented
        return self.working_hours + other.working_hours

    def __lt__(self, other):
        if not isinstance(other, BaseEmployee):
            return NotImplemented
        return self.working_hours < other.working_hours

    @staticmethod
    def validate_employee_code(emp_code):
        return len(emp_code) == 10 and emp_code.startswith("RKE") and emp_code[3:].isdigit()

    @classmethod
    def update_base_salary_rate(cls, new_rate):
        cls.base_salary_rate = new_rate

    @abstractmethod
    def calculate_salary(self): pass

    @abstractmethod
    def update_kpi(self, progress): pass


class Lecturer(BaseEmployee):
    def __init__(self, teaching_slots=0, **kwargs):
        super().__init__(**kwargs)
        self.teaching_slots = teaching_slots
        self.kpi_progress = 0

    def conduct_class(self):
        self.teaching_slots += 1
        self.add_hours(2)

    def update_kpi(self, progress):
        if progress <= 0:
            raise ValueError("Số liệu cập nhật hiệu suất không được nhỏ hơn hoặc bằng 0")
        self.kpi_progress = progress

    def calculate_salary(self):
        return self.working_hours * self.base_salary_rate + self.teaching_slots * 500000


class AdmissionStaff(BaseEmployee):
    def __init__(self, revenue_generated=0, kpi_target=100000000, **kwargs):
        super().__init__(**kwargs)
        self.revenue_generated = revenue_generated
        self.kpi_target = kpi_target

    def update_kpi(self, progress):
        if progress <= 0:
            raise ValueError("Số liệu cập nhật hiệu suất không được nhỏ hơn hoặc bằng 0")
        self.revenue_generated += progress

    def calculate_salary(self):
        return self.working_hours * self.base_salary_rate + self.revenue_generated * 0.05


class HybridManager(Lecturer, AdmissionStaff):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def calculate_salary(self):
        return (self.working_hours * self.base_salary_rate +
                self.teaching_slots * 500000 +
                self.revenue_generated * 0.05)

    def update_kpi(self, progress):
        AdmissionStaff.update_kpi(self, progress)


class VietcombankCorporateService:
    def transfer_salary(self, employee, amount):
        print(f"[VCB] Đã giải ngân {amount:,.0f} VND cho {employee.emp_code}")


class TechcombankCorporateService:
    def transfer_salary(self, employee, amount):
        print(f"[TCB] Đã giải ngân {amount:,.0f} VND cho {employee.emp_code}")


def execute_payroll(service, employee, amount):
    try:
        service.transfer_salary(employee, amount)
    except AttributeError:
        print("Cổng dịch vụ ngân hàng doanh nghiệp không hợp lệ hoặc chưa được liên kết liên thông kỹ thuật")


def show_info(emp):
    print(f"Loại: {type(emp).__name__}")
    print(f"Mã: {emp.emp_code}")
    print(f"Tên: {emp.full_name}")
    print(f"Giờ làm: {emp.working_hours}")
    if hasattr(emp, "teaching_slots"):
        print(f"Ca dạy: {emp.teaching_slots}")
    if hasattr(emp, "revenue_generated"):
        print(f"Doanh số: {emp.revenue_generated:,.0f}")
    print("MRO:", " -> ".join(c.__name__ for c in type(emp).mro()))


employees = []
current_employee = None
while True:
    choice = input("""
============== RIKKEI EDUCATION HR SIMULATOR PRO ===============
1. Tuyển dụng nhân sự mới (Chọn loại hợp đồng nhân sự)
2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)
3. Ghi nhận công nhật & Cập nhật KPI (Tính đa hình)
4. Tổng hợp quỹ lương và ngân sách chi trả
5. Kiểm tra gộp giờ làm việc & So sánh hiệu suất (Overloading)
6. Giải ngân lương qua Cổng thanh toán đối tác (Duck Typing)
7. Thoát chương trình
================================================================
Chọn chức năng (1-7): """).strip()
    match choice:
        case "1":
            t = input("1.Lecturer 2.Admission 3.Hybrid: ")
            code = input("Mã: ")
            if not BaseEmployee.validate_employee_code(code):
                print("Mã nhân sự không hợp lệ!")
                continue
            name = input("Họ tên: ")
            match t:
                case "1":
                    current_employee = Lecturer(emp_code=code, full_name=name)
                case "2":
                    current_employee = AdmissionStaff(emp_code=code, full_name=name)
                case "3":
                    current_employee = HybridManager(emp_code=code, full_name=name)
                case _:
                    print("Không hợp lệ")
                    continue
            employees.append(current_employee)
            print("Tuyển dụng thành công!")
        case "2":
            if current_employee: show_info(current_employee)
            else: print("Chưa có nhân sự.")
        case "3":
            if not current_employee:
                print("Chưa có nhân sự.")
                continue
            match input("1.Đứng lớp 2.Cập nhật KPI: "):
                case "1":
                    if isinstance(current_employee, (Lecturer, HybridManager)):
                        current_employee.conduct_class()
                        print("Đã ghi nhận ca dạy.")
                case "2":
                    current_employee.update_kpi(float(input("Giá trị: ")))
                    print("Cập nhật thành công!")
        case "4":
            if current_employee:
                print(f"Lương: {current_employee.calculate_salary():,.0f} VND")
        case "5":
            if len(employees) >= 2:
                other = employees[-2]
                print("So sánh:", current_employee < other)
                print("Tổng giờ:", current_employee + other)
        case "6":
            if current_employee:
                service = VietcombankCorporateService() if input("1.VCB 2.TCB: ") == "1" else TechcombankCorporateService()
                execute_payroll(service, current_employee, float(input("Số tiền: ")))
        case "7":
            print("Tạm biệt!")
            break
        case _:
            print("Lựa chọn không hợp lệ.")