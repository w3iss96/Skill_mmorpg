from django import forms
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView
from django.contrib.admin.views.decorators import staff_member_required
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.utils import timezone
from django.core.mail import send_mail, EmailMultiAlternatives, send_mass_mail
from django.conf import settings
from django.shortcuts import redirect
import random
import string
from .models import Advertisement, Reply, User, OneTimeCode, Newsletter
from .forms import CustomUserCreationForm, AdvertisementForm, ReplyForm, VerificationForm, NewsletterForm


# Базовое представление - список объявлений
class AdvertisementListView(ListView):
    model = Advertisement
    template_name = 'advertisements/list.html'
    context_object_name = 'advertisements'
    paginate_by = 10

    def get_queryset(self):
        queryset = Advertisement.objects.all().select_related('author')
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Advertisement.CATEGORY_CHOICES
        return context


# Создание объявления
class AdvertisementCreateView(LoginRequiredMixin, CreateView):
    model = Advertisement
    form_class = AdvertisementForm
    template_name = 'advertisements/create.html'
    success_url = reverse_lazy('advertisement_list')
    login_url = '/login/'

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Объявление успешно создано!')
        return super().form_valid(form)


class CustomLoginView(LoginView):
    template_name = 'registration/login.html'

    def form_invalid(self, form):
        messages.error(self.request, 'Ошибка входа! Проверьте имя пользователя и пароль.')
        return super().form_invalid(form)

    def get_success_url(self):
        return reverse_lazy('advertisement_list')


class AdvertisementUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Advertisement
    form_class = AdvertisementForm
    template_name = 'advertisements/update.html'

    login_url = '/login/'

    def get_queryset(self):
        """Ограничиваем queryset для безопасности"""
        if self.request.user.is_superuser:
            # Суперпользователь видит все объявления
            return Advertisement.objects.all()
        else:
            # Обычный пользователь видит только свои объявления
            return Advertisement.objects.filter(author=self.request.user)

    def get_success_url(self):
        messages.success(self.request, 'Объявление успешно обновлено!')
        return reverse_lazy('advertisement_detail', kwargs={'pk': self.object.pk})

    def test_func(self):
        """Проверяем, может ли пользователь редактировать объявление"""
        advertisement = self.get_object()
        # Разрешаем редактирование автору или суперпользователю
        return self.request.user == advertisement.author or self.request.user.is_superuser

    def handle_no_permission(self):
        """Обработка случая, когда нет прав на редактирование"""
        messages.error(self.request, 'Вы можете редактировать только свои объявления!')
        return redirect('advertisement_list')



# Детальная страница объявления (доступна всем, отклики - только авторизованным)
def advertisement_detail(request, pk):
    advertisement = get_object_or_404(Advertisement, pk=pk)

    # Проверяем авторизацию только для отправки откликов
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Для отправки отклика необходимо войти в систему.')
            return redirect('login')

        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.advertisement = advertisement
            reply.author = request.user
            reply.save()
            messages.success(request, 'Отклик успешно отправлен!')
            return redirect('advertisement_detail', pk=pk)
    else:
        form = ReplyForm()

    return render(request, 'advertisements/detail.html', {
        'advertisement': advertisement,
        'form': form
    })


# Мои отклики (только для авторизованных)
@login_required(login_url='/login/')
def my_replies(request):
    # Получаем все отклики на объявления пользователя
    replies = Reply.objects.filter(advertisement__author=request.user).select_related(
        'advertisement', 'author'
    )

    # Фильтрация по объявлению
    advertisement_id = request.GET.get('advertisement')
    if advertisement_id:
        replies = replies.filter(advertisement_id=advertisement_id)

    # Получаем все объявления пользователя для фильтра
    user_advertisements = Advertisement.objects.filter(author=request.user)

    return render(request, 'replies/my_replies.html', {
        'replies': replies,
        'user_advertisements': user_advertisements,
        'current_advertisement': advertisement_id or ''
    })

# Принятие отклика (только для авторизованных)
@login_required(login_url='/login/')
def accept_reply(request, pk):
    reply = get_object_or_404(Reply, pk=pk, advertisement__author=request.user)
    reply.is_accepted = True
    reply.save()
    messages.success(request, 'Отклик принят!')
    return redirect('my_replies')


# Удаление отклика (только для авторизованных)
@login_required(login_url='/login/')
def delete_reply(request, pk):
    reply = get_object_or_404(Reply, pk=pk, advertisement__author=request.user)
    reply.delete()
    messages.success(request, 'Отклик удален!')
    return redirect('my_replies')

# Регистрация пользователя
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Генерация кода подтверждения
            code = ''.join(random.choices(string.digits, k=6))
            OneTimeCode.objects.create(user=user, code=code)

            # Отправка письма с кодом
            try:
                send_mail(
                    'Код подтверждения регистрации - MMORPG Portal',
                    f'Здравствуйте, {user.username}!\n\n'
                    f'Ваш код подтверждения регистрации: {code}\n\n'
                    f'Введите этот код на странице подтверждения.\n'
                    f'С уважением,\nКоманда MMORPG Portal',
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
                messages.info(request,
                              'Код подтверждения отправлен на вашу почту! Проверьте папку "Спам" если не видите письмо.')
                return redirect('verify_email')
            except Exception as e:
                # Если ошибка отправки, покажем код на странице
                messages.warning(request, f'Не удалось отправить email. Ваш код: {code}')
                return redirect('verify_email')
    else:
        form = CustomUserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


# Подтверждение email
def verify_email(request):
    if request.method == 'POST':
        form = VerificationForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            try:
                otc = OneTimeCode.objects.get(code=code)
                user = otc.user
                user.is_verified = True
                user.save()
                otc.delete()
                login(request, user)
                messages.success(request, 'Email успешно подтвержден! Добро пожаловать!')
                return redirect('advertisement_list')
            except OneTimeCode.DoesNotExist:
                messages.error(request, 'Неверный код подтверждения')
                form.add_error('code', 'Неверный код')
    else:
        form = VerificationForm()

    return render(request, 'registration/verify.html', {'form': form})


# Профиль пользователя
@login_required(login_url='/login/')
def profile(request):
    """Страница профиля пользователя"""
    # Получаем объявления пользователя
    user_ads = Advertisement.objects.filter(author=request.user)
    # Получаем отклики пользователя на чужие объявления
    user_replies = Reply.objects.filter(author=request.user)
    # Получаем отклики на объявления пользователя
    replies_to_my_ads = Reply.objects.filter(advertisement__author=request.user)

    return render(request, 'registration/profile.html', {
        'user_ads': user_ads,
        'user_replies': user_replies,
        'replies_to_my_ads': replies_to_my_ads,
    })


# Выход из системы
def custom_logout(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Вы успешно вышли из системы.')
        return redirect('advertisement_list')
    return render(request, 'registration/logout.html')

@login_required(login_url='/login/')
def my_advertisements(request):
    """Страница с объявлениями пользователя"""
    advertisements = Advertisement.objects.filter(author=request.user).order_by('-created_at')
    return render(request, 'advertisements/my_ads.html', {
        'advertisements': advertisements
    })


# Список всех рассылок (только для staff)
class NewsletterListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Newsletter
    template_name = 'newsletter/list.html'
    context_object_name = 'newsletters'
    paginate_by = 10

    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        messages.error(self.request, 'Доступ только для администраторов!')
        return redirect('advertisement_list')


# Создание рассылки
class NewsletterCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Newsletter
    form_class = NewsletterForm
    template_name = 'newsletter/create.html'
    success_url = reverse_lazy('newsletter_list')

    def test_func(self):
        return self.request.user.is_staff

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Рассылка успешно создана!')
        return super().form_valid(form)

    def handle_no_permission(self):
        messages.error(self.request, 'Доступ только для администраторов!')
        return redirect('advertisement_list')


# Функция отправки рассылки
@staff_member_required
def send_newsletter(request, pk):
    newsletter = get_object_or_404(Newsletter, pk=pk)

    if newsletter.status != 'draft':
        messages.error(request, 'Рассылка уже отправлена или отправляется!')
        return redirect('newsletter_list')

    users = User.objects.filter(is_active=True, is_verified=True)  # Только верифицированные

    email_list = []
    subject = f"MMORPG Portal: {newsletter.title}"

    # Улучшенный текст письма
    message = f"""
Уважаемый пользователь!

{newsletter.content}

---
Это автоматическое уведомление от MMORPG Portal.
Вы получили это письмо, так как являетесь зарегистрированным пользователем нашего портала.

Если вы хотите отписаться от рассылок, посетите ваш профиль: {request.build_absolute_uri('/profile/')}

С уважением,
Команда MMORPG Portal
{request.build_absolute_uri('/')}
"""

    from_email = f"MMORPG Portal <{settings.DEFAULT_FROM_EMAIL}>"

    for user in users:
        if user.email:
            email_list.append(user.email)

    if not email_list:
        messages.error(request, 'Нет пользователей с email для отправки!')
        return redirect('newsletter_list')

    try:
        # Отправляем по одному письму с задержкой
        sent_count = 0
        for email in email_list:
            try:
                send_mail(
                    subject,
                    message,
                    from_email,
                    [email],
                    fail_silently=False,
                )
                sent_count += 1
                # Небольшая задержка между письмами
                import time
                time.sleep(1)
            except Exception as e:
                print(f"Ошибка отправки на {email}: {str(e)}")
                continue

        newsletter.status = 'sent'
        newsletter.sent_at = timezone.now()
        newsletter.save()

        messages.success(request, f'Рассылка успешно отправлена {sent_count} пользователям из {len(email_list)}!')

    except Exception as e:
        messages.error(request, f'Ошибка отправки рассылки: {str(e)}')
        newsletter.status = 'cancelled'
        newsletter.save()

    return redirect('newsletter_list')


class NewsletterForm(forms.ModelForm):
    scheduled_for = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        label='Запланировать отправку (необязательно)'
    )

    class Meta:
        model = Newsletter
        fields = ['title', 'content', 'scheduled_for']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
        }


@staff_member_required
def send_newsletter_batches(request, pk):
    newsletter = get_object_or_404(Newsletter, pk=pk)

    if newsletter.status != 'draft':
        messages.error(request, 'Рассылка уже отправлена или отправляется!')
        return redirect('newsletter_list')

    users = User.objects.filter(is_active=True, is_verified=True)
    email_list = [user.email for user in users if user.email]

    if not email_list:
        messages.error(request, 'Нет пользователей с email для отправки!')
        return redirect('newsletter_list')

    newsletter.status = 'sending'
    newsletter.save()

    # Отправляем асинхронно или редиректим на страницу прогресса
    # Здесь можно использовать Celery или Django Background Tasks

    messages.info(request,
                  f'Начата отправка рассылки на {len(email_list)} email адресов. Это может занять несколько минут.')
    return redirect('newsletter_list')


def send_html_newsletter(request, pk):
    newsletter = get_object_or_404(Newsletter, pk=pk)

    users = User.objects.filter(is_active=True, is_verified=True)

    subject = f"MMORPG Portal: {newsletter.title}"

    # HTML версия
    html_content = f"""
    <html>
    <body>
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #333;">MMORPG Portal</h2>
            <div style="background: #f5f5f5; padding: 20px; border-radius: 5px;">
                {newsletter.content.replace(chr(10), '<br>')}
            </div>
            <hr>
            <p style="color: #666; font-size: 12px;">
                Это автоматическое уведомление от MMORPG Portal.<br>
                <a href="{request.build_absolute_uri('/profile/')}">Управление подписками</a> | 
                <a href="{request.build_absolute_uri('/')}">Наш сайт</a>
            </p>
        </div>
    </body>
    </html>
    """

    # Текстовая версия
    text_content = f"""
MMORPG Portal

{newsletter.content}

---
Это автоматическое уведомление от MMORPG Portal.
Управление подписками: {request.build_absolute_uri('/profile/')}
"""

    sent_count = 0
    for user in users:
        if user.email:
            try:
                email = EmailMultiAlternatives(
                    subject,
                    text_content,
                    f"MMORPG Portal <{settings.DEFAULT_FROM_EMAIL}>",
                    [user.email]
                )
                email.attach_alternative(html_content, "text/html")
                email.send()
                sent_count += 1
                time.sleep(2)  # Увеличиваем задержку
            except Exception as e:
                print(f"Ошибка отправки на {user.email}: {str(e)}")

    newsletter.status = 'sent'
    newsletter.sent_at = timezone.now()
    newsletter.save()

    messages.success(request, f'Рассылка отправлена {sent_count} пользователям!')
    return redirect('newsletter_list')