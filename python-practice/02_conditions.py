# Python Practice: Conditions
# Exercises: age, login, membership, order price, temperature, and score.


# 1. Age check
age = int(input("Сколько вам лет?"))
if age < 18:
    print("Вы ребенок")
elif age < 30:
    print("Вы молодой взрослый")
else:
    print("Вы старпер, идите лесом ")


# 2. Login and password
login = input("Введите ваш логин")
if login == "admin":
    password = input("Какой у вас пароль?")
    if password == "12345":
        print("Вход выполнен")
    else:
        print("Неверный пароль")
else:
    print("Пользователь не найден")


# 3. Age and membership
age = int(input("Сколько вам лет?"))
if age < 18:
    print("Доступ запрещен")
else:
    membership = input("У вас есть абонемент?")
    if membership == "yes":
        print("Добро пожаловать")
    else:
        print("Сначала купите абонемент")


# 4. Order price and promo code
price = int(input("Какая стоимость заказа?"))
if price < 1000:
    print("Бесплатной доставки нет")
else:
    promocode = input("Есть ли промокод?")
    if promocode == "yes":
        print("Бесплатная доставка и скидка 10%")
    else:
        print("Бесплатная доставка")


# 5. Temperature
temperature = int(input("Какая температура?"))
if temperature < 10:
    print("Холодно")
elif temperature <= 25:
    print("Комфортно")
else:
    print("Жарко")


# 6. Score
score = int(input("Сколько у вас баллов?"))
if score < 40:
    print("Не сдал")
elif score <= 69:
    print("Удовлетворительно")
else:
    print("Хорошо")
