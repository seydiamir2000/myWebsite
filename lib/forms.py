from django import forms
from .models import *

class bookForm(forms.ModelForm):
    class Meta:
        model =Books
        fields= ['title','isbn','author',]

class MemberForm(forms.ModelForm):
    class Meta:
        model =Members
        fields =['first_name','last_name','email','phone']

class BorrowedForm(forms.ModelForm):
    class Meta:
        model =Borrow
        fields = ['member' ,'book','due_date',]

        widgets ={
            'return_date': forms.DateInput(attrs={'type':'date'}),
        }