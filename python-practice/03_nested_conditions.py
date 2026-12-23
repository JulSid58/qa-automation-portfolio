# Python Practice: Nested Conditions
# Exercises completed while practising nested if / else.


# 1. Login and password
login = input("Введите свой логин")
if login == "admin":
    password = input("Введите свой пароль")
    if password == "12345":
        print("Вход выполнен")
    else:
        print("Неверный пароль")
else:
    print("Пользователь не найден")


# 2. Car rental: driving licence and experience
liscense = input("Есть ли у вас водительские права?")
if liscense == "yes":
    experience = int(input("Какой у вас опыт вождения?"))
    if experience >= 3:
        print("Автомобиль доступен для аренды")
    else:
        print("Недостаточный стаж")
else:
    print("Аренда недоступна")


# 3. Online shop: product and payment
item = input("Есть ли товар в наличии?")
if item == "yes":
    money = input("Есть ли у вас деньги на карте?")
    if money == "yes":
        print("Заказ оформлен")
    else:
        print("Недостаточно средств")
else:
    print("Товар закончился")


# 4. Hotel booking: available rooms and bank card
rooms = input("Есть ли свободные комнаты?")
if rooms == "yes":
    card = input("Есть ли у вас банковская карта?")
    if card == "yes":
        print("Бронирование подтверждено")
    else:
        print("Необходима банковская карта")
else:
    print("Свободных номеров нет")


# 5. Concert ticket: tickets, money, and promo code
tickets = input("Есть ли у вас билеты?")
if tickets == "yes":
    money = input("Есть ли у вас деньги?")
    if money == "yes":
        promocode = input("Есть ли промокод?")
        if promocode == "yes":
            print("Билет куплен со скидкой")
        else:
            print("Билет куплен без скидки")
    else:
        print("Недостаточно средств")
else:
    print("Билетов нет")


# 6. Hotel booking: rooms, card, and promo code
rooms = input("Есть ли свободные номера?")

if rooms == "no":
    print("Свободных номеров нет")
else:
    card = input("Есть ли у вас карта?")

    if card == "no":
        print("Необходима банковская карта")
    else:
        promocode = input("Есть ли промокод?")

        if card == "yes" and promocode == "yes":
            print("Бронирование со скидкой 15%")
        else:
            print("Бронирование без скидки")
