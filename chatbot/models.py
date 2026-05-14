from django.db import models


class ChatHistory(models.Model):

    user_message = models.TextField()

    bot_reply = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        verbose_name = "Chat History"

        verbose_name_plural = "Chat Histories"

    def __str__(self):

        return self.user_message[:50]