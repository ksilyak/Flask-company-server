from urllib import request
from flask import Flask, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import date
from datetime import datetime
from calendar import monthrange
import calendar
app = Flask(__name__)
app.secret_key = 'key'
@app.route('/')
def main():
    return render_template('main.html')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///baza_danych2.db'    #database
db= SQLAlchemy(app)  #database
class User(db.Model):
    id = db.Column(db.String(100), nullable=False, unique=True, primary_key=True)     #argument primary_key=True always is added ro the field "id"
    password = db.Column(db.String(100), nullable=False)
    number=db.Column(db.String(20), nullable=False, unique=True)
    gender=db.Column(db.String(20), nullable=False)
    position=db.Column(db.String(20), nullable=False)
    contract=db.Column(db.String(20), nullable=False)
    name=db.Column(db.Text, nullable=False)
    email=db.Column(db.String(100), nullable=False, unique=True)
    birth_date=db.Column(db.Date, nullable=False)
    payment=db.Column(db.String(100), nullable=False, unique=True)

class Manager(db.Model):
    id = db.Column(db.String(100), nullable=False, unique=True, primary_key=True)
    password = db.Column(db.String(100), nullable=False)
    number=db.Column(db.String(20), nullable=False, unique=True)
    gender=db.Column(db.String(20), nullable=False)
    name=db.Column(db.Text, nullable=False)
    email=db.Column(db.String(100), nullable=False, unique=True)
    birth_date=db.Column(db.Date, nullable=False)
    department=db.Column(db.String(100), nullable=False)
    position=db.Column(db.String(20), nullable=False)
    contract=db.Column(db.String(20), nullable=False)

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), db.ForeignKey('user.id'), nullable=False)
    period = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    note = db.Column(db.Text)

class Shifts(db.Model):
    #__tablename__ = 'krr'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    month = db.Column( db.Integer, nullable=False)
    day = db.Column(db.Integer, nullable=False)
    text = db.Column( db.String(255))
@app.route('/pracownik', methods=['GET', 'POST'])
def pracownik():
    if request.method == 'POST':    #method is used when you send data
        id=request.form['id'] #adds the value of the html field "id" to the variable "id"
        password=request.form['password']  #adds the value of the html field "password" to the variable "password"
        user = User.query.filter_by(id=id, password=password).first()   #looking for user with this id and password and takes the first to variable "user"
        if user:
            session['user_id'] = user.id
            return redirect('/finalemp')
        else:
            return "Password is incorrect. Try again"
    return render_template('pracownik.html')

@app.route('/pracodawca', methods=['GET', 'POST'])
def pracodawca():
    if request.method == 'POST':
        id=request.form['id']
        password=request.form['password']
        manager = Manager.query.filter_by(id=id, password=password).first()
        if manager:
            session['manager_id'] = manager.id
            return redirect('/finalemppr')
        else:
            return "Password is incorrect. Try again"
    return render_template('pracodawca.html')

@app.route('/signuppr', methods=['GET', 'POST'])
def signuppr():
    if request.method == 'POST':
        id = request.form['id']
        password = request.form['password']
        number = request.form['number']
        gender = request.form['gender']
        position = request.form['position']
        contract = request.form['contract']
        name = request.form['name']
        email = request.form['email']
        day = int(request.form['birth_day'])
        month_name = request.form['birth_month']
        year = int(request.form['birth_year'])   #transform the type to int
        months = {                                                #dictionary
            'January': 1, 'February': 2, 'March': 3, 'April': 4,
            'May': 5, 'June': 6, 'July': 7, 'August': 8,
            'September': 9, 'October': 10, 'November': 11, 'December': 12
        }
        month = months[month_name]
        birth_date = date(year, month, day)    #making tha object with the help of "date"(module datetime)
        department=request.form['department']
        manager = Manager(
            id=id,
            password=password,
            number=number,
            gender=gender,
            position=position,
            contract=contract,
            name=name,
            email=email,
            birth_date=birth_date,
            department=department
        )
        try:
            db.session.add(manager)  #adding the object to the database(now it's like in the queque)
            db.session.commit() #finally adding the object to the database
            session['manager_id'] = manager.id  #the end of the session
            return redirect('/finalemppr')
        except Exception as e:
            return f"DataError: {e}"
    else:
        return render_template('signuppr.html')


@app.route('/payment')
def payment():
    user_id = session.get('user_id')  #takes the user_id from the current session
    if not user_id:
        return redirect('/signup')
    user = User.query.get(user_id) #looking for the user with this id
    payments = Payment.query.filter_by(user_id=user_id).all()   #looking for all the payments of the user with this id
    return render_template('payment.html', user=user, payments=payments)  #adding the objects "user" and "payments" so we can write them in html


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        id=request.form['id']
        password=request.form['password']
        number=request.form['number']
        gender=request.form['gender']
        position=request.form['position']
        contract=request.form['contract']
        name=request.form['name']
        email=request.form['email']
        day = int(request.form['birth_day'])
        month_name = request.form['birth_month']
        year = int(request.form['birth_year'])
        months = {
            'January': 1, 'February': 2, 'March': 3, 'April': 4,
            'May': 5, 'June': 6, 'July': 7, 'August': 8,
            'September': 9, 'October': 10, 'November': 11, 'December': 12
        }
        month = months[month_name]
        birth_date = date(year, month, day)
        payment=request.form['payment']
        user=User(
            id=id,
            password=password,
            number=number,
            gender=gender,
            position=position,
            contract=contract,
            name=name,
            email=email,
            birth_date=birth_date,
            payment=payment
        )
        try:
            db.session.add(user)
            db.session.commit()
            session['user_id']=user.id
            return redirect('/finalemp')
        except Exception as e:
            return f"DataError: {e}"
    else:
        return render_template('signup.html')

@app.route('/finalemppr')
def finalemppr():
    manager_id = session.get('manager_id')
    if not manager_id:
        return redirect('/signuppr')
    manager = Manager.query.get(manager_id)
    return render_template('finalemppr.html', manager=manager)

@app.route('/manage', methods=['GET', 'POST'])
def manage():
    if request.method == 'POST':
        id = request.form['id']
        user = User.query.filter_by(id=id).first()
        if user:
            session['user_id'] = user.id
            return redirect('/correct')
        else:
            return "ID is incorrect. Try again"
    return render_template('manage.html')
@app.route('/correct')
def correct():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/manage')
    user=User.query.get(user_id)
    return render_template('correct.html', user=user)

@app.route("/finalemp")
def finalemp():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/signup')
    user = User.query.get(user_id)
    return render_template('finalemp.html', user=user)

@app.route('/paymentpr', methods=['GET', 'POST'])
def paymentpr():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/correct')
    user = User.query.get(user_id)
    if request.method=='POST':
        period=request.form["period"]
        amount=request.form["amount"]
        status=request.form["status"]
        note=request.form["note"]
        payment=Payment(
            user_id=user.id,
            period=period,
            amount=amount,
            status=status,
            note=note
        )
        try:
            db.session.add(payment)
            db.session.commit()
            return redirect('/paymentpr')
        except Exception as e:
            return f"DataError: {e}"
    payments = Payment.query.filter_by(user_id=user_id).all()  #using it so we can show all the payments of this user
    return render_template('paymentpr.html', user=user, payments=payments)


@app.route('/shiftspr', methods=['GET', 'POST'])
def shiftspr():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/correct')
    user = User.query.get(user_id)
    years = list(range(2020, datetime.now().year + 2))

    if request.method == 'POST':
        selected_year = int(request.form.get('year'))
        selected_month = int(request.form.get('month'))

        existing_shifts = Shifts.query.filter_by(user_id=user.id, year=selected_year, month=selected_month).all()
        shifts_dict = {(s.year, s.month, s.day): s for s in existing_shifts}
        to_add = []
        to_update = []
        to_delete = []
        for key, value in request.form.items():
            if key.startswith('shift_'):  #if field starts with "shift_"
                _, y, m, d = key.split('_')  #split into 4 parts
                y, m, d = int(y), int(m), int(d)
                value = value.strip() #delete spaces

                shift = shifts_dict.get((y, m, d)) #looking for the note with certain year,month and day in dictionary
                if value:
                    if shift:
                        if shift.text != value:
                            shift.text = value
                            to_update.append(shift)
                    else:
                        new_shift = Shifts(user_id=user.id, year=y, month=m, day=d, text=value)
                        to_add.append(new_shift)
                else:
                    if shift:
                        to_delete.append(shift)
        try:
            for shift in to_add:
                db.session.add(shift)
            for shift in to_delete:
                db.session.delete(shift)

            db.session.commit()
        except Exception as e:
            db.session.rollback()  #in the case of the problem do transaction rollback.
            print('Error saving shifts:', e)

        return redirect(url_for('shiftspr', year=selected_year, month=selected_month))

    else:
        selected_year = request.args.get('year', default=datetime.now().year, type=int)
        selected_month = request.args.get('month', default=datetime.now().month, type=int)

    days_in_month = calendar.monthrange(selected_year, selected_month)[1]

    shifts_list = Shifts.query.filter_by(user_id=user.id, year=selected_year, month=selected_month).all()
    shifts = {shift.day: shift.text for shift in shifts_list}

    return render_template('shiftspr.html',
                           years=years,
                           selected_year=selected_year,
                           selected_month=selected_month,
                           days_in_month=days_in_month,
                           shifts=shifts)
@app.route('/shifts')
def shifts():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/correct')
    user = User.query.get(user_id)
    current_year = datetime.now().year  #get the current year
    years = list(range(current_year - 5, current_year + 1))  #make the list of the last years
    selected_year = int(request.args.get('year', current_year))  #take the year from url parametres in get requests(when user choose the year and press the button, browser makes url)
    selected_month = int(request.args.get('month', datetime.now().month))
    shifts_query = Shifts.query.filter_by(  #looking for all the recordings where user_id=user_id and so on
        user_id=user_id,
        year=selected_year,
        month=selected_month
    ).all()
    shifts = {shift.day: shift.text for shift in shifts_query}  #makes the dictionary(key: day of the month, value: note from shifts_query)
    days_in_month = monthrange(selected_year, selected_month)[1]   #function monthrange returns the day of the week of the first day in this month and the amount of days in the month
    return render_template(  #arguments: objects we show on the html page
        'shifts.html',
        user=user,
        shifts=shifts,
        selected_year=selected_year,
        selected_month=selected_month,
        years=list(range(current_year - 5, current_year + 1)),
        days_in_month=days_in_month
    )

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  #creates the database
    app.run(host='0.0.0.0', port=5000, debug=True)  #turns on the web server
