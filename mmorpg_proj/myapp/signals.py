from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Reply
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Reply)
def send_reply_notification(sender, instance, created, **kwargs):
    if created:
        try:
            send_mail(
                'Новый отклик на ваше объявление - MMORPG Portal',
                f'Здравствуйте!\n\n'
                f'Пользователь {instance.author.username} оставил отклик на ваше объявление "{instance.advertisement.title}":\n\n'
                f'{instance.text}\n\n'
                f'Вы можете просмотреть и управлять откликами в вашем профиле.\n\n'
                f'С уважением,\nКоманда MMORPG Portal',
                settings.DEFAULT_FROM_EMAIL,
                [instance.advertisement.author.email],
                fail_silently=False,
            )
            logger.info(f"✅Уведомление об отклике отправлено на {instance.advertisement.author.email}")
        except Exception as e:
            logger.error(f"❌Ошибка отправки уведомления об отклике: {e}")
            # Можно добавить fallback - запись в базу или другое уведомление

@receiver(post_save, sender=Reply)
def send_accept_notification(sender, instance, **kwargs):
    if instance.is_accepted:
        try:
            send_mail(
                'Ваш отклик принят! - MMORPG Portal',
                f'Здравствуйте, {instance.author.username}!\n\n'
                f'Ваш отклик на объявление "{instance.advertisement.title}" был принят автором!\n\n'
                f'Текст вашего отклика: {instance.text}\n\n'
                f'Свяжитесь с автором для дальнейшего общения.\n\n'
                f'С уважением,\nКоманда MMORPG Portal',
                settings.DEFAULT_FROM_EMAIL,
                [instance.author.email],
                fail_silently=False,
            )
            logger.info(f"✅Уведомление о принятии отправлено на {instance.author.email}")
        except Exception as e:
            logger.error(f"❌Ошибка отправки уведомления о принятии: {e}")