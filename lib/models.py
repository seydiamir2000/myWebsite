from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


# Create your models here.
#نویسنده
class Author(models.Model):
    name =models.CharField(max_length=100)
    birth_date= models.DateField(null=True)
    nationality= models.CharField(max_length=50)
    bio =models.CharField(max_length=600)

    def __str__(self):
        return self.name

#دسته بندی گتاب ها
class Category(models.Model):
    title =models.CharField(max_length=100)
    description =models.CharField(max_length=500,null=True,blank=True)

    def __str__(self):
        return self.title

#کتاب
class Books(models.Model):
    title = models.CharField(max_length=200)
    isbn =models.CharField(max_length=20,unique=True)
    author =models.ForeignKey(Author,on_delete=models.CASCADE)
    category =models.ForeignKey(Category,on_delete=models.CASCADE)
    publish_date=models.DateField(null=True,blank=True)
    pages= models.PositiveIntegerField(default=0)
    available_copies=models.PositiveIntegerField(default=1)
    total_copies=models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.title}({self.author.name})"

    # def save(self, *args, **kwargs):
    #     super().save(*args, **kwargs)


    def is_available(self):
        return not Borrow.objects.filter(book=self,returned=False).exists()

    def __str__(self):
        return self.title



class Members(models.Model):
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone =models.CharField(max_length=15)
    membership_date=models.DateField(default=timezone.now)
    is_active =models.BooleanField(default=True)
    code = models.IntegerField(unique=True,null=True,blank=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if not self.code:
            self.code = 1000 + self.id
            super().save(update_fields=['code'])

    def __str__(self):
        return f"{self.first_name}({self.last_name})"

class Borrow(models.Model):
    STATUS_CHOICES =(
        ('borrowed','borrowed'),
        ('returned','returned'),
    )
    member = models.ForeignKey(Members, on_delete=models.CASCADE)
    book = models.ForeignKey(Books,on_delete=models.CASCADE)
    borrow_date = models.DateField(auto_now=True)
    due_date =models.DateField(null=True,blank=True)
    return_date =models.DateField(null=True,blank=True)
    status =models.CharField(max_length=20,choices=STATUS_CHOICES,default='borrowed')
    def __str__(self):
        return f"{self.member} borrowed {self.book}"
    def clean(self):
        if self.status == "borrwed" and self.book:
            if self.book.available_copies <1:
                raise ValidationError("این کتاب موجود نیست و نمیتوان آن را امانت داد")
    def is_late(self):
        if not self.return_date:
            return False
        return  self.return_date > self.due_date
    def calculate_fine_amount(self):
        if not self.is_late:
            return 0
        days_late =(self.return_date-self.due_date).days
        daily_rate =5000 #مبلغ جریمه برای هر روز
        return daily_rate * days_late
    # 1) اعتبارسنجی قبل از ذخیره
    # def clean(self):
    #     if self.status == "borrowed" and self.book:
    #         if self.book.available_copies < 1:
    #             raise ValidationError("این کتاب موجود نیست و نمی‌توان آن را امانت داد.")

    # 2) همه چیز اینجا انجام می‌شود
    def save(self, *args, **kwargs):
        # اجرا شدن clean به صورت دستی
        self.clean()

        # آیا رکورد جدید است؟ (Borrow جدید)
        is_new = self.pk is None

        # گرفتن اطلاعات قبلی (برای حالت ویرایش)
        old_status = None
        if not is_new:
            old_status = Borrow.objects.get(pk=self.pk).status

        # ذخیره Borrow
        super().save(*args, **kwargs)

        # === مدیریت موجودی ===

        # ⮞ اگر Borrow جدید باشد:
        if is_new and self.status == "borrowed":
            self.book.available_copies -= 1
            self.book.save()

        # ⮞ اگر ویرایش شده و از borrowed → returned تغییر کرده باشد
        if not is_new and old_status == "borrowed" and self.status == "returned":
            self.book.available_copies += 1
            self.book.save()

    def is_late(self):
        if not self.return_date:
            return False
        return self.return_date > self.due_date

#-------------------Fine----------------------
class Fine(models.Model):
    borrow =models.OneToOneField(Borrow,on_delete=models.CASCADE)
    amount =models.PositiveIntegerField(default=0)
    paid=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Fine for {self.borrow.id}-{self.amount}"
