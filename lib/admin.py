from django.contrib import admin
from .models import Author,Category,Books,Members,Borrow
# Register your models here.
from django.contrib import admin
from .models import Author, Category, Books, Members, Borrow


@admin.register(Books)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "available_copies", "total_copies")
    list_filter = ("category", "author")
    search_fields = ("title", "isbn")


@admin.register(Members)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "email", "is_active", "membership_date")
    search_fields = ("first_name", "last_name", "email")


@admin.register(Borrow)
class BorrowAdmin(admin.ModelAdmin):
    list_display = ("member", "book", "borrow_date", "due_date", "return_date", "status", "is_late_display")
    list_filter = ("status",)
    search_fields = ("member__first_name", "member__last_name", "book__title")

    def is_late_display(self, obj):
        return obj.is_late()
    is_late_display.boolean = True
    is_late_display.short_description = "دیرکرد؟"


admin.site.register(Author)
admin.site.register(Category)
