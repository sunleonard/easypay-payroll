from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date, timedelta
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///easypay.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    middle_initial = db.Column(db.String(5), nullable=True)
    position = db.Column(db.String(100), nullable=False)
    paygrade = db.Column(db.Float, nullable=True)  # For salary employees
    per_hour_rate = db.Column(db.Float, nullable=True)  # For wage employees
    pay_type = db.Column(db.String(20), nullable=False)  # 'salary' or 'wage'
    is_active = db.Column(db.Boolean, default=True)
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    bonuses = db.relationship('Bonus', backref='employee', lazy=True, cascade='all, delete-orphan')
    loans = db.relationship('Loan', backref='employee', lazy=True, cascade='all, delete-orphan')
    time_logs = db.relationship('TimeLog', backref='employee', lazy=True, cascade='all, delete-orphan')
    
    @property
    def full_name(self):
        """Return the full name of the employee"""
        if self.middle_initial:
            return f"{self.first_name} {self.middle_initial}. {self.last_name}"
        return f"{self.first_name} {self.last_name}"

class Bonus(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    bonus_type = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date_granted = db.Column(db.Date, default=date.today)
    description = db.Column(db.Text)

class Loan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    loan_type = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    deduction_amount = db.Column(db.Float, nullable=False)
    remaining_balance = db.Column(db.Float, nullable=False)
    date_granted = db.Column(db.Date, default=date.today)
    description = db.Column(db.Text)

class TimeLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    login_time = db.Column(db.Time, nullable=False)
    logout_time = db.Column(db.Time, nullable=True)
    project = db.Column(db.String(100), nullable=True)
    hours_worked = db.Column(db.Float, nullable=True)
    regular_hours = db.Column(db.Float, nullable=True)
    overtime_hours = db.Column(db.Float, nullable=True)

class PayrollRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    processing_date = db.Column(db.Date, nullable=False)
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    regular_hours = db.Column(db.Float, default=0)
    overtime_hours = db.Column(db.Float, default=0)
    regular_pay = db.Column(db.Float, default=0)
    overtime_pay = db.Column(db.Float, default=0)
    bonus_pay = db.Column(db.Float, default=0)
    loan_deductions = db.Column(db.Float, default=0)
    gross_pay = db.Column(db.Float, default=0)
    net_pay = db.Column(db.Float, default=0)
    
    # Relationship
    employee = db.relationship('Employee', backref='payroll_records')

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/employees')
def employees():
    employees = Employee.query.filter_by(is_active=True).all()
    return render_template('employees.html', employees=employees)

@app.route('/employee/new', methods=['GET', 'POST'])
def new_employee():
    if request.method == 'POST':
        # Get pay rates from form
        paygrade = float(request.form['paygrade']) if request.form['paygrade'] else None
        per_hour_rate = float(request.form['per_hour_rate']) if request.form['per_hour_rate'] else None
        
        # Auto-calculate the other rate based on pay type
        if request.form['pay_type'] == 'salary' and paygrade:
            per_hour_rate = paygrade / 160  # 40 hours * 4 weeks
        elif request.form['pay_type'] == 'wage' and per_hour_rate:
            paygrade = per_hour_rate * 160  # 40 hours * 4 weeks
        
        employee = Employee(
            employee_id=request.form['employee_id'],
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            middle_initial=request.form['middle_initial'] if request.form['middle_initial'] else None,
            position=request.form['position'],
            pay_type=request.form['pay_type'],
            paygrade=paygrade,
            per_hour_rate=per_hour_rate
        )
        
        try:
            db.session.add(employee)
            db.session.commit()
            flash('Employee created successfully!', 'success')
            return redirect(url_for('employees'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating employee: {str(e)}', 'error')
    
    return render_template('employee_form.html')

@app.route('/employee/edit/<int:id>', methods=['GET', 'POST'])
def edit_employee(id):
    employee = Employee.query.get_or_404(id)
    
    if request.method == 'POST':
        # Get pay rates from form
        paygrade = float(request.form['paygrade']) if request.form['paygrade'] else None
        per_hour_rate = float(request.form['per_hour_rate']) if request.form['per_hour_rate'] else None
        
        # Auto-calculate the other rate based on pay type
        if request.form['pay_type'] == 'salary' and paygrade:
            per_hour_rate = paygrade / 160  # 40 hours * 4 weeks
        elif request.form['pay_type'] == 'wage' and per_hour_rate:
            paygrade = per_hour_rate * 160  # 40 hours * 4 weeks
        
        employee.employee_id = request.form['employee_id']
        employee.first_name = request.form['first_name']
        employee.last_name = request.form['last_name']
        employee.middle_initial = request.form['middle_initial'] if request.form['middle_initial'] else None
        employee.position = request.form['position']
        employee.pay_type = request.form['pay_type']
        employee.paygrade = paygrade
        employee.per_hour_rate = per_hour_rate
        
        try:
            db.session.commit()
            flash('Employee updated successfully!', 'success')
            return redirect(url_for('employees'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating employee: {str(e)}', 'error')
    
    return render_template('employee_form.html', employee=employee)

@app.route('/employee/delete/<int:id>')
def delete_employee(id):
    employee = Employee.query.get_or_404(id)
    employee.is_active = False  # Soft delete
    
    try:
        db.session.commit()
        flash('Employee deactivated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deactivating employee: {str(e)}', 'error')
    
    return redirect(url_for('employees'))

@app.route('/employee/<int:id>/bonuses')
def employee_bonuses(id):
    employee = Employee.query.get_or_404(id)
    return render_template('bonuses.html', employee=employee)

@app.route('/employee/<int:id>/bonus/new', methods=['GET', 'POST'])
def new_bonus(id):
    employee = Employee.query.get_or_404(id)
    
    if request.method == 'POST':
        bonus = Bonus(
            employee_id=id,
            bonus_type=request.form['bonus_type'],
            amount=float(request.form['amount']),
            description=request.form['description']
        )
        
        try:
            db.session.add(bonus)
            db.session.commit()
            flash('Bonus added successfully!', 'success')
            return redirect(url_for('employee_bonuses', id=id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding bonus: {str(e)}', 'error')
    
    return render_template('bonus_form.html', employee=employee)

@app.route('/employee/<int:id>/loans')
def employee_loans(id):
    employee = Employee.query.get_or_404(id)
    return render_template('loans.html', employee=employee)

@app.route('/employee/<int:id>/loan/new', methods=['GET', 'POST'])
def new_loan(id):
    employee = Employee.query.get_or_404(id)
    
    if request.method == 'POST':
        amount = float(request.form['amount'])
        loan = Loan(
            employee_id=id,
            loan_type=request.form['loan_type'],
            amount=amount,
            deduction_amount=float(request.form['deduction_amount']),
            remaining_balance=amount,
            description=request.form['description']
        )
        
        try:
            db.session.add(loan)
            db.session.commit()
            flash('Loan added successfully!', 'success')
            return redirect(url_for('employee_loans', id=id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding loan: {str(e)}', 'error')
    
    return render_template('loan_form.html', employee=employee)

@app.route('/import_data', methods=['GET', 'POST'])
def import_data():
    if request.method == 'POST':
        if 'csv_file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['csv_file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and file.filename.endswith('.csv'):
            try:
                import csv
                import io
                from datetime import datetime, time
                
                stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
                csv_input = csv.DictReader(stream)
                
                imported_count = 0
                errors = []
                
                for row_num, row in enumerate(csv_input, start=2):
                    try:
                        # Validate employee exists
                        employee = Employee.query.filter_by(employee_id=row['employee_id']).first()
                        if not employee:
                            errors.append(f"Row {row_num}: Employee {row['employee_id']} not found")
                            continue
                        
                        # Parse date
                        work_date = datetime.strptime(row['date'], '%Y-%m-%d').date()
                        
                        # Parse times
                        login_time = datetime.strptime(row['login'], '%H:%M').time()
                        logout_time = datetime.strptime(row['logout'], '%H:%M').time() if row.get('logout') else None
                        
                        # Calculate hours if logout time exists
                        total_hours, regular_hours, overtime_hours = 0, 0, 0
                        if logout_time:
                            total_hours, regular_hours, overtime_hours = calculate_hours(login_time, logout_time)
                        
                        # Create time log entry
                        time_log = TimeLog(
                            employee_id=employee.id,
                            date=work_date,
                            login_time=login_time,
                            logout_time=logout_time,
                            project=row.get('project', ''),
                            hours_worked=total_hours,
                            regular_hours=regular_hours,
                            overtime_hours=overtime_hours
                        )
                        
                        db.session.add(time_log)
                        imported_count += 1
                        
                    except ValueError as e:
                        errors.append(f"Row {row_num}: Invalid date/time format - {str(e)}")
                    except KeyError as e:
                        errors.append(f"Row {row_num}: Missing required column - {str(e)}")
                    except Exception as e:
                        errors.append(f"Row {row_num}: {str(e)}")
                
                if imported_count > 0:
                    db.session.commit()
                    flash(f'Successfully imported {imported_count} time records', 'success')
                    
                if errors:
                    for error in errors[:10]:  # Show first 10 errors
                        flash(error, 'error')
                    if len(errors) > 10:
                        flash(f'... and {len(errors) - 10} more errors', 'error')
                
            except Exception as e:
                db.session.rollback()
                flash(f'Error processing file: {str(e)}', 'error')
        else:
            flash('Please upload a CSV file', 'error')
    
    return render_template('import_data.html')

@app.route('/payroll', methods=['GET', 'POST'])
def payroll():
    if request.method == 'POST':
        try:
            processing_date = datetime.strptime(request.form['processing_date'], '%Y-%m-%d').date()
            period_start = datetime.strptime(request.form['period_start'], '%Y-%m-%d').date()
            period_end = datetime.strptime(request.form['period_end'], '%Y-%m-%d').date()
            
            # Get all active employees
            employees = Employee.query.filter_by(is_active=True).all()
            processed_count = 0
            
            for employee in employees:
                # Get time logs for the period
                time_logs = TimeLog.query.filter(
                    TimeLog.employee_id == employee.id,
                    TimeLog.date >= period_start,
                    TimeLog.date <= period_end,
                    TimeLog.logout_time.isnot(None)  # Only complete logs
                ).all()
                
                # Calculate total hours
                total_regular_hours = sum(log.regular_hours or 0 for log in time_logs)
                total_overtime_hours = sum(log.overtime_hours or 0 for log in time_logs)
                
                # Calculate pay based on employee type
                regular_pay = 0
                overtime_pay = 0
                
                if employee.pay_type == 'salary':
                    # For salary employees, pay full salary if they worked at least some hours
                    # Add overtime pay for hours over standard work week (40 hours)
                    regular_pay = employee.paygrade or 0
                    if total_overtime_hours > 0 and employee.per_hour_rate:
                        overtime_pay = total_overtime_hours * (employee.per_hour_rate * 1.5)
                elif employee.pay_type == 'wage':
                    # For wage employees, pay based on hours worked
                    hourly_rate = employee.per_hour_rate or 0
                    regular_pay = total_regular_hours * hourly_rate
                    overtime_pay = total_overtime_hours * (hourly_rate * 1.5)
                
                # Calculate bonuses for the period
                bonuses = Bonus.query.filter(
                    Bonus.employee_id == employee.id,
                    Bonus.date_granted >= period_start,
                    Bonus.date_granted <= period_end
                ).all()
                bonus_pay = sum(bonus.amount for bonus in bonuses)
                
                # Calculate loan deductions
                active_loans = Loan.query.filter(
                    Loan.employee_id == employee.id,
                    Loan.remaining_balance > 0
                ).all()
                
                loan_deductions = 0
                for loan in active_loans:
                    deduction = min(loan.deduction_amount, loan.remaining_balance)
                    loan_deductions += deduction
                    loan.remaining_balance -= deduction
                
                # Calculate totals
                gross_pay = regular_pay + overtime_pay + bonus_pay
                net_pay = gross_pay - loan_deductions
                
                # Create payroll record
                payroll_record = PayrollRecord(
                    employee_id=employee.id,
                    processing_date=processing_date,
                    period_start=period_start,
                    period_end=period_end,
                    regular_hours=total_regular_hours,
                    overtime_hours=total_overtime_hours,
                    regular_pay=regular_pay,
                    overtime_pay=overtime_pay,
                    bonus_pay=bonus_pay,
                    loan_deductions=loan_deductions,
                    gross_pay=gross_pay,
                    net_pay=net_pay
                )
                
                db.session.add(payroll_record)
                processed_count += 1
            
            db.session.commit()
            flash(f'Payroll processed successfully for {processed_count} employees', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error processing payroll: {str(e)}', 'error')
    
    # Get recent payroll records for display
    recent_payrolls = PayrollRecord.query.order_by(PayrollRecord.processing_date.desc()).limit(10).all()
    
    return render_template('payroll.html', recent_payrolls=recent_payrolls)

# Utility functions
def calculate_hours(login_time, logout_time):
    """Calculate regular and overtime hours from login/logout times"""
    if not logout_time:
        return 0, 0, 0
    
    # Convert times to datetime for calculation
    login_dt = datetime.combine(date.today(), login_time)
    logout_dt = datetime.combine(date.today(), logout_time)
    
    # Handle overnight shifts
    if logout_dt < login_dt:
        logout_dt = datetime.combine(date.today() + timedelta(days=1), logout_time)
    
    total_hours = (logout_dt - login_dt).total_seconds() / 3600
    
    if total_hours <= 8:
        return total_hours, total_hours, 0
    else:
        return total_hours, 8, total_hours - 8

# Initialize database
def create_tables():
    """Create database tables if they don't exist"""
    with app.app_context():
        db.create_all()

if __name__ == '__main__':
    # Create tables before running the app
    create_tables()
    app.run(debug=True)