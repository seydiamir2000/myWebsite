from django.shortcuts import render, redirect, get_object_or_404
from .models import Books, Members, Borrow
from django.utils import timezone
from .forms import *


def home(request):
    books = Books.objects.all()
    return render(request, 'lib/home.html', {'books': books})


def add_book(request):
    if request.method == 'POST':
        form = bookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lib:home')
    else:
        form = bookForm()

    return render(request, 'lib/add_book.html', {'form': form})


def add_member(request):
    if request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lib:home')
    else:
        form = MemberForm()

    return render(request, 'lib/add_member.html', {'form': form})


def borrow_book(request):
    if request.method == 'POST':
        form = BorrowedForm(request.POST)
        if form.is_valid():
            book = form.cleaned_data['book']

            if Borrow.objects.filter(book=book, returned=False).exists():
                return render(request, 'lib/borrow_book.html', {
                    'form': form,
                    'error': 'This book is already borrowed.'
                })

            form.save()
            return redirect('lib:home')
    else:
        form = BorrowedForm()

    return render(request, 'lib/borrow_book.html', {'form': form})
def return_book(request, borrow_id):
    borrow = get_object_or_404(Borrow, id=borrow_id)

    borrow.returned = True
    borrow.return_date = timezone.now().date()
    borrow.save()

    return redirect('lib:home')
def borrowed_list(request):
    borrows = Borrow.objects.filter(returned=False)
    return render(request, 'lib/borrowed_list.html', {'borrows': borrows})
