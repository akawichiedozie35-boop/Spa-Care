from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Service, Appointment
from .forms import AppointmentForm


def home(request):
    services = Service.objects.all()

    return render(
        request,
        'appointments/home.html',
        {'services': services}
    )

@login_required
def book_appointment(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)

        if form.is_valid():

            appointment = form.save(commit=False)
            appointment.customer = request.user
            appointment.save()

            return redirect('my_appointments')

    else:
        form = AppointmentForm()

    return render(
        request,
        'appointments/book.html',
        {'form': form}
    )



def book_appointment(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)

        if form.is_valid():
            appointment = form.save(commit=False)

            if request.user.is_authenticated:
                appointment.customer = request.user
                appointment.save()
                return redirect('my_appointments')

    else:
        form = AppointmentForm()

    return render(
        request,
        'appointments/book.html',
        {'form': form}
    )


@login_required
def my_appointments(request):
    appointments = Appointment.objects.filter(
        Customer=request.user
    ).order_by('-date', '-time')

    return render(
        request,
        'appointments/my_appointments.html',
        {'appointments': appointments}
    )


def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        password2 = request.POST['password2']

        if password != password2:
            messages.error(request, 'Passwords do not match.')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            password=password
        )

        login(request, user)

        return redirect('home')

    return render(request, 'appointments/register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'appointments/login.html')

def user_logout(request):
    logout(request)
    return redirect('home')

@login_required
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        Customer=request.user
    )

    if request.method == 'POST':
        appointment.delete()
        messages.success(
            request,
            'Appointment cancelled successfully.'
        )

    return redirect('my_appointments')
