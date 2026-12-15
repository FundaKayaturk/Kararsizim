from django.contrib import admin

from .models import Option, Poll, Vote


class OptionInline(admin.TabularInline):
    model = Option
    extra = 0
    max_num = 5


@admin.register(Poll)
class PollAdmin(admin.ModelAdmin):
    list_display = ["question", "author", "is_hidden", "created_at"]
    list_editable = ["is_hidden"]
    list_filter = ["is_hidden", "created_at"]
    list_select_related = ["author"]
    search_fields = ["question", "author__username"]
    raw_id_fields = ["author"]
    inlines = [OptionInline]


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    """Oylar kesindir: yönetici görebilir ve silebilir, ekleyip değiştiremez."""

    list_display = ["poll", "option", "user", "created_at"]
    list_select_related = ["poll", "option", "user"]
    search_fields = ["poll__question"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
