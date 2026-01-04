from django.db import models


# ===========================
# Клиенты
# ===========================
class Client(models.Model):
    first_name = models.CharField("Имя", max_length=50)
    last_name = models.CharField("Фамилия", max_length=50)
    phone = models.CharField("Телефон", max_length=20)
    comment = models.TextField("Комментарий", blank=True)

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    class Meta:
        verbose_name = "Клиента"
        verbose_name_plural = "Клиенты"


# ===========================
# Мастера
# ===========================
class Employee(models.Model):
    first_name = models.CharField("Имя", max_length=50)
    last_name = models.CharField("Фамилия", max_length=50)
    phone = models.CharField("Телефон", max_length=20)

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    class Meta:
        verbose_name = "Сотрудника"
        verbose_name_plural = "Сотрудники"


# ===========================
# Автомобили
# ===========================
class Car(models.Model):
    brand = models.CharField("Марка", max_length=50)
    model = models.CharField("Модель", max_length=50)
    mileage = models.PositiveIntegerField("Пробег", blank=True, null=True)
    vin = models.CharField("VIN", max_length=17, blank=True)
    license_plate = models.CharField("Госномер", max_length=15)

    owner = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        verbose_name="Владелец",
        related_name="cars"
    )

    def __str__(self):
        return f"{self.brand} {self.model} ({self.license_plate})"

    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили клиентов"

