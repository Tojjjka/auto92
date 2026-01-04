from django.contrib import admin
from django.http import JsonResponse, HttpResponse
from django.urls import path
from django.utils.html import format_html
from django.utils import timezone
import datetime
import csv

from .models import Order, OrderWork, OrderPart, Work, WorkType, OrderWorkMaster
from core.models import Employee


# ===========================
# Inline для мастеров конкретной работы
# ===========================
class OrderWorkMasterInline(admin.TabularInline):
    model = OrderWorkMaster
    extra = 1
    autocomplete_fields = ('master',)
    fk_name = 'order_work'
# ===========================
# Работы в заказе
# ===========================
class OrderWorkInline(admin.TabularInline):
    model = OrderWork
    extra = 1
    fields = ('work', 'price', 'master_percent',)
    autocomplete_fields = ('work',)

    # Подключаем Inline мастеров под каждой работой
    def get_inline_instances(self, request, obj=None):
        inline_instances = []
        inline_instances.append(OrderWorkMasterInline(self.model, self.admin_site))
        return inline_instances
    #
    # display_masters.short_description = "Мастера"

# ===========================
# Запчасти
# ===========================
class OrderPartInline(admin.TabularInline):
    model = OrderPart
    extra = 1
    fields = ('name', 'quantity', 'price')

# ===========================
# Заказ-наряд
# ===========================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('number', 'car', 'client', 'status_display', 'date', 'total_sum_display')
    readonly_fields = ('date', 'total_sum_display_html')
    inlines = [OrderWorkInline, OrderPartInline]
    autocomplete_fields = ('car', 'client')

    fieldsets = (
        (None, {
            'fields': ('car', 'client', 'status', 'date', 'date_completed', 'total_sum_display_html')
        }),
    )

    # Отображение суммы
    def total_sum_display(self, obj):
        return f"{obj.total_sum_cached:.2f}"

    total_sum_display.short_description = "Итоговая сумма"

    def total_sum_display_html(self, obj):
        return format_html(
            '<div style="font-weight:bold; font-size:16px;">'
            'Итоговая сумма: <span id="total_sum_display">{}</span>'
            '</div>',
            f"{obj.total_sum_cached:.2f}"
        )

    total_sum_display_html.short_description = "Итоговая сумма"

    # Отображение статуса с иконкой и готовностью
    def status_display(self, obj):
        icon = "🛠️" if obj.status == 'IN_PROGRESS' else "✅"
        return format_html("{} {}", icon, obj.get_status_display())

    status_display.short_description = "Статус"

    # Смена статуса на готово с установкой даты
    def save_model(self, request, obj, form, change):
        if 'status' in form.changed_data and obj.status == 'DONE' and not obj.date_completed:
            obj.date_completed = timezone.now()
        super().save_model(request, obj, form, change)

    # Пересчёт суммы
    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        order = form.instance
        order.total_sum_cached = order.total_sum()
        order.save(update_fields=['total_sum_cached'])

    # Кнопка отчёта
    # change_list_template = "admin/orders/order/change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('report-by-master/', self.admin_site.admin_view(self.report_by_master), name='report-by-master'),
        ]
        return custom_urls + urls

    def report_by_master(self, request):
        master_id = request.GET.get('master')
        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')

        employees = Employee.objects.all()

        if master_id and date_from and date_to:
            master = Employee.objects.get(pk=master_id)
            df = datetime.datetime.strptime(date_from, "%Y-%m-%d")
            dt = datetime.datetime.strptime(date_to, "%Y-%m-%d") + datetime.timedelta(days=1)

            works = OrderWork.objects.filter(
                orderworkmaster__master=master,
                order__date_completed__range=(df, dt)
            ).distinct()

            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="report_{master}.csv"'
            writer = csv.writer(response)
            writer.writerow(['Заказ-наряд', 'Работа', 'Стоимость работы', 'Процент мастера', 'Заработная плата'])

            total_sum = 0
            total_salary = 0

            for ow in works:
                masters_count = ow.orderworkmaster_set.count()
                split_percent = ow.master_percent / masters_count
                salary = ow.price * split_percent / 100
                total_sum += ow.price
                total_salary += salary
                writer.writerow([ow.order.number, ow.work.name, ow.price, f"{split_percent:.2f}%", f"{salary:.2f}"])

            writer.writerow([])
            writer.writerow(['Итого', '', total_sum, '', total_salary])
            return response

    class Media:
        js = ('orders/js/order_inline.js',)


# ===========================
# Работы
# ===========================
@admin.register(Work)
class WorkAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'master_percent')
    search_fields = ('name',)

    def get_urls(self):
        urls = super().get_urls()
        return [
            path(
                'json/<int:pk>/',
                self.admin_site.admin_view(self.work_json),
                name='work-json'
            )
        ] + urls

    def work_json(self, request, pk):
        work = self.get_object(request, pk)
        return JsonResponse({
            'price': float(work.price),
            'master_percent': float(work.master_percent),
        })


@admin.register(WorkType)
class WorkTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'base_price', 'base_percent', 'active')
