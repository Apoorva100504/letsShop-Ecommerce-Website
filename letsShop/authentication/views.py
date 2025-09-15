from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import JsonResponse
from django.views import View
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
import json
from .forms import SignUpForm, SignInForm
from .models import User

# ------------------ Web Views ------------------ #

class SignUpView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = SignUpForm()
        return render(request, 'authentication/signup.html', {'form': form})
    
    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])  # ✅ Uses make_password internally
            user.save()
            messages.success(request, 'Account created successfully! Please sign in.')
            return redirect('signin')
        return render(request, 'authentication/signup.html', {'form': form})


class SignInView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = SignInForm()
        return render(request, 'authentication/signin.html', {'form': form})
    
    def post(self, request):
        form = SignInForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            try:
                user = User.objects.get(email=email)
                if user.check_password(password):  # ✅ Uses check_password internally
                    login(request, user)  # ✅ Django session login
                    token = user.generate_jwt_token()
                    response = redirect('home')
                    response.set_cookie('jwt_token', token, httponly=True)
                    messages.success(request, f'Welcome back, {user.first_name}!')
                    return response
                else:
                    messages.error(request, 'Invalid email or password.')
            except User.DoesNotExist:
                messages.error(request, 'No account found with this email. Please sign up first.')
        
        return render(request, 'authentication/signin.html', {'form': form})


class SignOutView(View):
    def get(self, request):
        logout(request)
        response = redirect('signin')
        response.delete_cookie('jwt_token')
        messages.success(request, 'You have been signed out successfully.')
        return response


# ------------------ API Views ------------------ #

@api_view(['POST'])
def api_signup(request):
    """API endpoint for user registration"""
    try:
        data = json.loads(request.body)
        if User.objects.filter(email=data.get('email')).exists():
            return Response({'error': 'Email already exists'}, status=status.HTTP_400_BAD_REQUEST)
        
        user = User.objects.create(
            username=data.get('username'),
            email=data.get('email'),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            date_of_birth=data.get('date_of_birth')
        )
        user.set_password(data.get('password'))  # ✅ Uses Django's hasher
        user.save()

        return Response({'message': 'User created successfully'}, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def api_signin(request):
    """API endpoint for user authentication"""
    try:
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')
        
        try:
            user = User.objects.get(email=email)
            if user.check_password(password):  # ✅ Uses Django's hasher
                token = user.generate_jwt_token()
                return Response({
                    'token': token,
                    'user': {
                        'id': user.id,
                        'email': user.email,
                        'first_name': user.first_name,
                        'last_name': user.last_name
                    }
                }, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def api_verify_token(request):
    """API endpoint to verify JWT token"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        user = User.verify_jwt_token(token)
        
        if user:
            return Response({
                'valid': True,
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name
                }
            }, status=status.HTTP_200_OK)
        else:
            return Response({'valid': False}, status=status.HTTP_401_UNAUTHORIZED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
