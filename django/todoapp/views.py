from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TodoForm
from .models import Todo


def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        password2 = request.POST.get('password2', '').strip()

        if not username or not email or not password or not password2:
            return render(request, 'todoapp/signup.html', {'error': 'All fields are required'})

        if password != password2:
            return render(request, 'todoapp/signup.html', {'error': 'Passwords do not match'})

        if User.objects.filter(username=username).exists():
            return render(request, 'todoapp/signup.html', {'error': 'Username already taken'})

        if User.objects.filter(email=email).exists():
            return render(request, 'todoapp/signup.html', {'error': 'Email already registered'})

        user = User.objects.create_user(username=username, email=email, password=password, first_name=username)
        login(request, user)
        return redirect('home')

    return render(request, 'todoapp/signup.html')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        remember = request.POST.get('remember')

        # Try to authenticate with username or email
        user = authenticate(request, username=email, password=password)
        
        if user is None:
            # Try as email by finding the user first
            try:
                user_obj = User.objects.get(email=email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass

        if user is not None:
            login(request, user)
            if remember:
                request.session.set_expiry(1209600)  # 2 weeks
            return redirect('home')
        else:
            return render(request, 'todoapp/login.html', {'error': 'Invalid username/email or password'})

    return render(request, 'todoapp/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def home(request):
    query = request.GET.get('q', '').strip()
    todos = Todo.objects.filter(user=request.user).order_by('-created_at')

    if query:
        todos = todos.filter(title__icontains=query) | todos.filter(description__icontains=query)

    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            todo = form.save(commit=False)
            todo.user = request.user
            todo.save()
            return redirect('home')
    else:
        form = TodoForm()

    # Get count of todos by status
    all_todos = Todo.objects.filter(user=request.user)
    status_counts = {
        'pending': all_todos.filter(status='pending').count(),
        'todo': all_todos.filter(status='todo').count(),
        'inprogress': all_todos.filter(status='inprogress').count(),
        'completed': all_todos.filter(status='completed').count(),
    }

    return render(request, 'todoapp/home.html', {
        'todos': todos,
        'form': form,
        'query': query,
        'status_counts': status_counts,
        'user': request.user
    })


@login_required(login_url='login')
def update_todo(request, todo_id):
    todo = get_object_or_404(Todo, pk=todo_id, user=request.user)
    if request.method == 'POST':
        form = TodoForm(request.POST, instance=todo)
        if form.is_valid():
            form.save()
            return redirect('home')
    return render(request, 'todoapp/edit.html', {'todo': todo, 'form': TodoForm(instance=todo)})


@login_required(login_url='login')
def delete_todo(request, todo_id):
    todo = get_object_or_404(Todo, pk=todo_id, user=request.user)
    todo.delete()
    return redirect('home')


@login_required(login_url='login')
def change_status(request, todo_id):
    todo = get_object_or_404(Todo, pk=todo_id, user=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Todo.STATUS_CHOICES):
            todo.status = new_status
            todo.save()
    return redirect('home')
