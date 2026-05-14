from django.contrib import admin

from django.utils.timezone import now

from django.utils.html import format_html

from .models import ChatHistory


@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):

    list_display = (

        "id",

        "short_message",

        "created_at",

        "message_type"
    )

    search_fields = (

        "user_message",

        "bot_reply"
    )

    list_filter = (

        "created_at",
    )

    ordering = (

        "-created_at",
    )

    readonly_fields = (

        "user_message",

        "bot_reply",

        "created_at"
    )

    # --------------------------------
    # ADMIN DASHBOARD STATS
    # --------------------------------

    def changelist_view(

        self,

        request,

        extra_context=None
    ):

        total_chats = (
            ChatHistory.objects.count()
        )

        today_chats = (
            ChatHistory.objects.filter(

                created_at__date=now().date()

            ).count()
        )

        syllabus_count = (
            ChatHistory.objects.filter(

                user_message__icontains="syllabus"

            ).count()
        )

        exam_count = (
            ChatHistory.objects.filter(

                user_message__icontains="exam"

            ).count()
        )

        placement_count = (
            ChatHistory.objects.filter(

                user_message__icontains="placement"

            ).count()
        )

        extra_context = (
            extra_context or {}
        )

        extra_context[
            "total_chats"
        ] = total_chats

        extra_context[
            "today_chats"
        ] = today_chats

        extra_context[
            "syllabus_count"
        ] = syllabus_count

        extra_context[
            "exam_count"
        ] = exam_count

        extra_context[
            "placement_count"
        ] = placement_count

        return super().changelist_view(

            request,

            extra_context=extra_context
        )

    # --------------------------------
    # SHORT MESSAGE
    # --------------------------------

    def short_message(self, obj):

        return obj.user_message[:60]

    short_message.short_description = (
        "Student Query"
    )

    # --------------------------------
    # QUERY TYPE
    # --------------------------------

    def message_type(self, obj):

        msg = obj.user_message.lower()

        if "syllabus" in msg:

            color = "#2563eb"
            label = "Syllabus"

        elif "exam" in msg:

            color = "#dc2626"
            label = "Exams"

        elif "placement" in msg:

            color = "#059669"
            label = "Placements"

        elif "admission" in msg:

            color = "#7c3aed"
            label = "Admissions"

        else:

            color = "#6b7280"
            label = "General"

        return format_html(

            f'''
            <span style="
                background:{color};
                color:white;
                padding:4px 10px;
                border-radius:20px;
                font-size:12px;
                font-weight:600;
            ">
                {label}
            </span>
            '''
        )

    message_type.short_description = (
        "Category"
    )