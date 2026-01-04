from django.db import models
from django.utils import timezone
from core.models import Car, Client, Employee

# ===========================
# Виды работ
# ===========================
class WorkType(models.Model):
    name = models.CharField("Название работы", max_length=100)
    base_price = models.DecimalField("Базовая цена", max_digits=10, decimal_places=2)
    base_percent = models.DecimalField("Базовый % мастера", max_digits=5, decimal_places=2, default=0)
    active = models.BooleanField("Активна", default=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Запчасти"
        verbose_name_plural = "Запчасти"

# ===========================
# Виды работ
# ===========================
class Work(models.Model):
    name = models.CharField("Название работы", max_length=100)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    master_percent = models.DecimalField("Процент мастера", max_digits=5, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.name} — {self.price}"

    class Meta:
        verbose_name = "Виды работ"
        verbose_name_plural = "Виды работ"

# ===========================
# Заказ-наряд
# ===========================
class Order(models.Model):
    STATUS_CHOICES = (
        ('IN_PROGRESS', 'В работе'),
        ('DONE', 'Готов'),
    )
    number = models.AutoField("Номер заказ-наряда", primary_key=True)
    car = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name="Автомобиль")
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name="Клиент")
    date = models.DateTimeField("Дата создания", auto_now_add=True)
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default='IN_PROGRESS')
    date_completed = models.DateTimeField("Дата завершения", blank=True, null=True)

    total_sum_cached = models.DecimalField(
        "Итоговая сумма",
        max_digits=10,
        decimal_places=2,
        default=0
    )

    def total_sum(self):
        work_sum = sum(ow.total_price() for ow in self.orderwork_set.all())
        part_sum = sum(op.total_price() for op in self.orderpart_set.all())
        return work_sum + part_sum

    def __str__(self):
        return f"Заказ-наряд #{self.number} — {self.car}"

    class Meta:
        verbose_name = "Заказ-наряд"
        verbose_name_plural = "Заказ-наряды"

# ===========================
# Работы в заказе
# ===========================
class OrderWork(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    work = models.ForeignKey(Work, on_delete=models.CASCADE)
    price = models.DecimalField("Цена работы", max_digits=10, decimal_places=2)
    master_percent = models.DecimalField("Процент мастера", max_digits=5, decimal_places=2)

    def total_price(self):
        return self.price

    def __str__(self):
        return f"{self.work.name} — {self.price}"

# ===========================
# Мастера, выполнявшие работу
# ===========================
class OrderWorkMaster(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, verbose_name="Заказ-наряд")
    order_work = models.ForeignKey(OrderWork, on_delete=models.CASCADE, verbose_name="Работа")
    master = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name="Мастер")

    # masters = models.ManyToManyField(
    #     Employee,
    #     verbose_name="Мастера",
    #     blank=True
    # )

    def __str__(self):
        return f"{self.master} — {self.order_work.work.name}"

    class Meta:
        verbose_name = "Мастер по работе"
        verbose_name_plural = "Мастера по работам"

# ===========================
# Запчасти
# ===========================
class OrderPart(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    name = models.CharField("Название запчасти", max_length=100)
    quantity = models.PositiveIntegerField("Количество", default=1)
    price = models.DecimalField("Цена за единицу", max_digits=10, decimal_places=2)

    def total_price(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.name} x{self.quantity} — {self.total_price()}"
