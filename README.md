# EasyPay Payroll System

A simple payroll processing web application built with Flask that tracks employee login/logout times and calculates pay based on an 8-hour workday with overtime calculations.

## Features

- **Employee Management**: Full CRUD operations for employees
- **Pay Types**: Support for both salary and wage employees
- **Bonuses & Loans**: Track employee bonuses and loan deductions
- **Time Tracking**: Import login/logout data from CSV files
- **Payroll Processing**: Automatic calculation of regular and overtime hours
- **Simple Interface**: Clean, responsive web interface

## Setup Instructions

### 1. Create Project Directory
```bash
mkdir easypay-payroll
cd easypay-payroll
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create Directory Structure
```
easypay-payroll/
├── app.py                  # Main application file
├── requirements.txt        # Python dependencies
├── templates/             # HTML templates directory
│   ├── base.html
│   ├── index.html
│   ├── employees.html
│   ├── employee_form.html
│   ├── bonuses.html
│   ├── bonus_form.html
│   ├── loans.html
│   ├── loan_form.html
│   ├── import_data.html
│   └── payroll.html
└── instance/              # Database files (auto-created)
    └── easypay.db
```

### 5. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Usage

### 1. Employee Management
- Navigate to "Employees" to add, edit, or manage employees
- Set pay type as either "Salary" or "Wage"
- Add bonuses and loans for individual employees

### 2. Data Import
- Use "Import Data" to upload CSV files with login/logout times
- CSV format: `employee_id,date,login,logout,project`
- Example: `EMP001,2024-01-15,08:00,17:00,Project A`

### 3. Payroll Processing
- Go to "Payroll" to process payroll for a specific period
- System automatically calculates:
  - Regular hours (up to 8 per day)
  - Overtime (over 8 hours at 1.5x rate)
  - Bonuses and loan deductions

## Pay Calculation Rules

- **Regular Hours**: First 8 hours of each day
- **Overtime**: Hours beyond 8 per day (1.5x hourly rate)
- **Salary Employees**: Fixed pay (with overtime if applicable)
- **Wage Employees**: Paid per hour worked
- **Bonuses**: Added to gross pay
- **Loans**: Deducted per payroll period

## Database Schema

The application uses SQLite with the following main tables:
- `Employee`: Basic employee information
- `Bonus`: Employee bonuses
- `Loan`: Employee loans and deductions
- `TimeLog`: Login/logout time records
- `PayrollRecord`: Processed payroll data

## Development Notes

- Built with Flask and SQLAlchemy
- Uses Bootstrap 5 for responsive UI
- SQLite database for simplicity
- No authentication required (add as needed)
- Ready for integration with larger systems


## ✨ Features

### 👥 Employee Management
- **Full CRUD Operations** - Create, read, update, and delete employees
- **Separate Name Fields** - First name, middle initial, and last name
- **Flexible Pay Types** - Support for both salary and hourly wage employees
- **Smart Calculations** - Auto-calculate hourly rate from salary and vice versa
- **Soft Delete** - Employee off-boarding without data loss

### 💰 Compensation Management
- **Bonuses** - Track and manage employee bonuses by type
- **Loans** - Manage employee loans with automatic payroll deductions
- **Dual Pay System** - Salary (fixed monthly) and Wage (hourly) employees

### ⏰ Time Tracking
- **CSV Import** - Bulk import login/logout data from CSV files
- **Automatic Calculations** - Convert time logs to regular and overtime hours
- **8-Hour Standard** - Regular hours up to 8/day, overtime at 1.5x rate
- **Project Tracking** - Optional project assignment per time entry

### 📊 Payroll Processing
- **Period-Based Processing** - Process payroll for any date range
- **Overtime Calculations** - Automatic 1.5x pay for hours over 8/day
- **Deductions** - Automatic loan deductions from net pay
- **YTD Tracking** - Year-to-date payroll records

### 🎨 User Interface
- **Responsive Design** - Bootstrap 5 for mobile-friendly interface
- **Real-time Calculations** - Live salary/wage conversions
- **Intuitive Navigation** - Easy-to-use dashboard and forms
- **Flash Messages** - User feedback for all operations

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

## 📝 Usage

### Adding Employees
1. Navigate to **Employees** → **Add Employee**
2. Enter employee details with separate name fields
3. Choose **Salary** or **Wage** pay type
4. Enter either monthly salary OR hourly rate (the other calculates automatically)
5. Add bonuses and loans as needed

### Importing Time Data
1. Go to **Import Data**
2. Prepare CSV file with format: `employee_id,date,login,logout,project`
3. Example:
   ```csv
   EMP001,2024-01-15,08:00,17:00,Project A
   EMP002,2024-01-15,09:00,18:30,Project B
   ```
4. Upload and import - system calculates hours automatically

### Processing Payroll
1. Navigate to **Payroll**
2. Set processing date and pay period dates
3. Click **Process Payroll**
4. System automatically:
   - Calculates regular (≤8 hrs) and overtime (>8 hrs) hours
   - Applies appropriate pay rates
   - Adds bonuses and deducts loans
   - Creates payroll records

## 🏗️ Technical Details

### Pay Calculation Formula
- **Monthly to Hourly**: `Hourly Rate = Monthly Salary ÷ 160 hours`
- **Hourly to Monthly**: `Monthly Salary = Hourly Rate × 160 hours`
- **160 hours** = 40 hours/week × 4 weeks/month

### Overtime Rules
- **Regular Hours**: First 8 hours of each day
- **Overtime Hours**: Hours beyond 8 per day
- **Overtime Rate**: 1.5x the regular hourly rate

### Database Schema
- **Employee**: Core employee information with name fields
- **Bonus**: Employee bonuses by type and amount
- **Loan**: Employee loans with deduction tracking
- **TimeLog**: Daily login/logout records with calculated hours
- **PayrollRecord**: Processed payroll data with all calculations

## 🛠️ Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: Bootstrap 5, Jinja2 templates
- **File Processing**: Python CSV module
- **Development**: Flask development server

## 📁 Project Structure

```
easypay-payroll/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/            # HTML templates
│   ├── base.html         # Base template with navigation
│   ├── index.html        # Dashboard
│   ├── employees.html    # Employee list
│   ├── employee_form.html # Employee create/edit form
│   ├── bonuses.html      # Employee bonuses
│   ├── bonus_form.html   # Bonus form
│   ├── loans.html        # Employee loans
│   ├── loan_form.html    # Loan form
│   ├── import_data.html  # CSV import interface
│   └── payroll.html      # Payroll processing
└── instance/             # Database files (auto-created)
    └── easypay.db        # SQLite database
```

## 🔮 Future Enhancements

- [ ] User authentication and role-based access
- [ ] Advanced reporting and analytics
- [ ] Email notifications for payroll processing
- [ ] Integration with accounting systems (QuickBooks, etc.)
- [ ] Tax calculation features
- [ ] Time clock interface for real-time punch in/out
- [ ] Mobile app for employees
- [ ] Export payroll to PDF/Excel
- [ ] Multi-company support