from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Advertisement, Reply, OneTimeCode, Newsletter


# Кастомная админка для пользователей
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_verified', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('is_verified', 'is_staff', 'is_active', 'date_joined')
    search_fields = ('username', 'email')
    ordering = ('-date_joined',)

    # Действия для массового управления
    actions = ['make_verified', 'make_unverified', 'activate_users', 'deactivate_users']

    def make_verified(self, request, queryset):
        """Пометить пользователей как верифицированных"""
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} пользователей помечены как верифицированные')

    make_verified.short_description = "Пометить выбранных пользователей как верифицированных"

    def make_unverified(self, request, queryset):
        """Пометить пользователей как неверифицированных"""
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} пользователей помечены как неверифицированные')

    make_unverified.short_description = "Пометить выбранных пользователей как неверифицированных"

    def activate_users(self, request, queryset):
        """Активировать пользователей"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} пользователей активированы')

    activate_users.short_description = "Активировать выбранных пользователей"

    def deactivate_users(self, request, queryset):
        """Деактивировать пользователей"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} пользователей деактивированы')

    deactivate_users.short_description = "Деактивировать выбранных пользователей"

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('email',)}),
        ('Permissions',
         {'fields': ('is_verified', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'is_verified', 'is_staff', 'is_active')}
         ),
    )


# Админка для объявлений
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'created_at', 'updated_at', 'reply_count')
    list_filter = ('category', 'created_at', 'author')
    search_fields = ('title', 'content', 'author__username')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'

    def reply_count(self, obj):
        return obj.replies.count()

    reply_count.short_description = 'Кол-во откликов'


# Админка для откликов
class ReplyAdmin(admin.ModelAdmin):
    list_display = ('advertisement', 'author', 'created_at', 'is_accepted')
    list_filter = ('is_accepted', 'created_at', 'advertisement__category')
    search_fields = ('text', 'author__username', 'advertisement__title')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'


# Админка для кодов подтверждения
class OneTimeCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'code', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'code')
    readonly_fields = ('created_at',)


# Админка для рассылок
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'sent_at', 'status', 'created_at']
    list_filter = ['status', 'sent_at', 'created_at']
    search_fields = ['title', 'content', 'author__username']
    readonly_fields = ['created_at', 'sent_at']

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'content', 'author', 'status')
        }),
        ('Даты', {
            'fields': ('created_at', 'scheduled_for', 'sent_at'),
            'classes': ('collapse',)
        }),
    )


# Регистрация моделей в админке
admin.site.register(User, CustomUserAdmin)
admin.site.register(Advertisement, AdvertisementAdmin)
admin.site.register(Reply, ReplyAdmin)
admin.site.register(OneTimeCode, OneTimeCodeAdmin)
admin.site.register(Newsletter, NewsletterAdmin)

# Опционально: изменим заголовок админки
admin.site.site_header = "MMORPG Portal - Администрирование"
admin.site.site_title = "MMORPG Portal Admin"
admin.site.index_title = "Добро пожаловать в панель управления MMORPG Portal"