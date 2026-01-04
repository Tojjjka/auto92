from django.db import models


class WorkType(models.Model):
    name = models.CharField("Название работы", max_length=100)
    base_price = models.DecimalField(
        "Базовая стоимость",
        max_digits=10,
        decimal_places=2
    )
    base_percent = models.DecimalField(
        "Базовый % мастеру",
        max_digits=5,
        decimal_places=2
    )
    active = models.BooleanField("Активна", default=True)

    class Meta:
        verbose_name = "Вид работы"
        verbose_name_plural = "Виды работ"

    def __str__(self):
        return self.name
