# ==========================================
# QUIZ MANAGEMENT SYSTEM
# Python + MySQL
# ==========================================

import mysql.connector
from datetime import datetime

# ==========================================
# DATABASE CONNECTION
# ==========================================

HOST = "localhost"
USER = "root"
PASSWORD = "akriti"          # Change if needed
DATABASE = "quiz_app"        # Change if your database name is different

ADMIN_PASSWORD = "admin123"


def connect_db():
    try:
        connection = mysql.connector.connect(
            host=HOST,
            user=USER,
            password=PASSWORD,
            database=DATABASE
        )

        return connection

    except mysql.connector.Error as e:
        print("\nDatabase Connection Failed!")
        print(e)
        return None


# ==========================================
# MAIN MENU
# ==========================================

def main_menu():

    while True:

        print("\n")
        print("=" * 50)
        print("      QUIZ MANAGEMENT SYSTEM")
        print("=" * 50)
        print("1. Start Quiz")
        print("2. Admin Logs")
        print("3. Score Card")
        print("4. Leaderboard")
        print("5. Exit")
        print("=" * 50)

        try:

            choice = int(input("Enter your choice: "))

            if choice == 1:
                start_quiz()

            elif choice == 2:
                admin_logs()

            elif choice == 3:
                score_card()

            elif choice == 4:
                leaderboard()

            elif choice == 5:

                ch = input("Are you sure you want to exit? (y/n): ")

                if ch.lower() == "y":
                    print("\nThank You!")
                    break

            else:
                print("Invalid Choice!")

        except ValueError:
            print("Please enter numbers only.")


# ==========================================
# START QUIZ
# ==========================================

def start_quiz():

    mydb = connect_db()

    if mydb is None:
        return

    mycursor = mydb.cursor()

    print("\n========== START QUIZ ==========\n")

    name = input("Enter your name: ").strip()

    if name == "":
        print("Name cannot be empty.")
        mydb.close()
        return

    now = datetime.now()

    login_date = now.date()
    login_time = now.strftime("%H:%M:%S")

    sql = """
    INSERT INTO login_logs(student_name,login_date,login_time)
    VALUES(%s,%s,%s)
    """

    mycursor.execute(sql,(name,login_date,login_time))
    mydb.commit()

    mycursor.execute("SELECT DISTINCT subject FROM questions")

    subjects = mycursor.fetchall()

    print("\nAvailable Subjects\n")

    for i,subject in enumerate(subjects,start=1):
        print(i,".",subject[0])

    while True:

        try:

            choice = int(input("\nChoose Subject : "))

            if 1<=choice<=len(subjects):
                break

            else:
                print("Invalid Choice")

        except ValueError:
            print("Enter numbers only.")

    subject = subjects[choice-1][0]

    mycursor.execute(
        "SELECT COUNT(*) FROM questions WHERE subject=%s",
        (subject,)
    )

    total = mycursor.fetchone()[0]

    while True:

        try:

            number = int(input(f"\nHow many questions? (1-{total}) : "))

            if 1<=number<=total:
                break

            else:
                print("Invalid Number")

        except ValueError:
            print("Enter numbers only.")

    sql = """
    SELECT
    question,
    option1,
    option2,
    option3,
    option4,
    answer

    FROM questions

    WHERE subject=%s

    ORDER BY RAND()

    LIMIT %s
    """

    mycursor.execute(sql,(subject,number))

    questions = mycursor.fetchall()

    score = 0

    print("\n")
    print("="*50)
    print("QUIZ STARTS")
    print("="*50)

    for i,q in enumerate(questions,start=1):

        print("\nQuestion",i)
        print(q[0])

        print("1.",q[1])
        print("2.",q[2])
        print("3.",q[3])
        print("4.",q[4])

        while True:

            try:

                ans = int(input("Enter Answer (1-4): "))

                if ans in [1,2,3,4]:
                    break

                else:
                    print("Choose between 1 and 4.")

            except ValueError:
                print("Enter numbers only.")

        if ans==q[5]:

            print("Correct!\n")
            score+=1

        else:

            print("Wrong!")

            print("Correct Answer :")

            if q[5]==1:
                print("1.",q[1])

            elif q[5]==2:
                print("2.",q[2])

            elif q[5]==3:
                print("3.",q[3])

            else:
                print("4.",q[4])

    wrong = number-score

    percentage = (score/number)*100

    if percentage>=90:
        grade="A+"

    elif percentage>=80:
        grade="A"

    elif percentage>=70:
        grade="B"

    elif percentage>=60:
        grade="C"

    elif percentage>=50:
        grade="D"

    else:
        grade="F"

    print("\n")
    print("="*50)
    print("QUIZ COMPLETED")
    print("="*50)

    print("Name :",name)
    print("Subject :",subject)
    print("Correct :",score)
    print("Wrong :",wrong)
    print("Score :",score,"/",number)
    print("Percentage :",round(percentage,2),"%")
    print("Grade :",grade)

    if percentage==100:
        print("Outstanding!")

    elif percentage>=80:
        print("Excellent Work!")

    elif percentage>=60:
        print("Good Job!")

    else:
        print("Keep Practicing!")

    sql="""
    INSERT INTO scores
    (
    student_name,
    subject,
    score,
    total_questions,
    percentage,
    quiz_date,
    quiz_time
    )

    VALUES(%s,%s,%s,%s,%s,%s,%s)
    """

    values=(
        name,
        subject,
        score,
        number,
        percentage,
        login_date,
        login_time
    )

    mycursor.execute(sql,values)

    mydb.commit()

    mycursor.close()

    mydb.close()

    while True:

        print("\n1. Main Menu")
        print("2. Exit")

        ch=input("Enter Choice : ")

        if ch=="1":
            return

        elif ch=="2":
            print("Thank You!")
            exit()

        else:
            print("Invalid Choice.")

# ==========================================
# ADMIN LOGS
# ==========================================

def admin_logs():

    password = input("\nEnter Admin Password: ")

    if password != ADMIN_PASSWORD:
        print("Incorrect Password!")
        return

    mydb = connect_db()

    if mydb is None:
        return

    mycursor = mydb.cursor()

    sql = """
    SELECT log_id,
           student_name,
           login_date,
           login_time
    FROM login_logs
    ORDER BY log_id
    """

    mycursor.execute(sql)

    logs = mycursor.fetchall()

    print("\n")
    print("="*70)
    print("LOGIN LOGS")
    print("="*70)

    if not logs:

        print("No Login Records Found.")

    else:

        print("{:<8}{:<20}{:<18}{:<15}".format(
            "ID","NAME","DATE","TIME"
        ))

        print("-"*70)

        for row in logs:

            print("{:<8}{:<20}{:<18}{:<15}".format(
                row[0],
                row[1],
                str(row[2]),
                str(row[3])
            ))

    mycursor.close()
    mydb.close()

    input("\nPress Enter to return to Main Menu...")

# ==========================================
# SCORE CARD
# ==========================================

def score_card():

    student = input("\nEnter Student Name : ")

    mydb = connect_db()

    if mydb is None:
        return

    mycursor = mydb.cursor()

    sql = """
    SELECT
    subject,
    score,
    total_questions,
    percentage,
    quiz_date,
    quiz_time

    FROM scores

    WHERE student_name=%s

    ORDER BY quiz_date DESC
    """

    mycursor.execute(sql,(student,))

    records = mycursor.fetchall()

    print("\n")
    print("="*90)
    print("SCORE CARD")
    print("="*90)

    if not records:

        print("No Record Found.")

    else:

        print("{:<15}{:<10}{:<10}{:<12}{:<15}{:<12}".format(
            "Subject",
            "Score",
            "Total",
            "Percent",
            "Date",
            "Time"
        ))

        print("-"*90)

        for row in records:

            print("{:<15}{:<10}{:<10}{:<12}{:<15}{:<12}".format(
                row[0],
                row[1],
                row[2],
                str(round(row[3],2))+"%",
                str(row[4]),
                str(row[5])
            ))

    mycursor.close()
    mydb.close()

    input("\nPress Enter to return to Main Menu...")

def leaderboard():

    mydb = connect_db()

    if mydb is None:
        return

    mycursor = mydb.cursor()

    sql = """
    SELECT
    student_name,
    subject,
    score,
    total_questions,
    percentage

    FROM scores

    ORDER BY
    percentage DESC,
    score DESC

    LIMIT 10
    """

    mycursor.execute(sql)

    records = mycursor.fetchall()

    print("\n")
    print("="*90)
    print("TOP 10 LEADERBOARD")
    print("="*90)

    if not records:

        print("No Scores Available.")

    else:

        print("{:<6}{:<20}{:<15}{:<10}{:<10}{:<10}".format(
            "Rank",
            "Name",
            "Subject",
            "Score",
            "Total",
            "%"
        ))

        print("-"*90)

        rank = 1
        for row in records:
            print("{:<6}{:<20}{:<15}{:<10}{:<10}{:<10}".format(
                rank,
                row[0],
                row[1],
                row[2],
                row[3],
                str(round(row[4],2))
            ))
            rank += 1
    mycursor.close()
    mydb.close()
    input("\nPress Enter to return to Main Menu...")

if __name__ == "__main__":
    db = connect_db()
    if db:
        print("\nConnected to MySQL Successfully!")
        db.close()
        main_menu()