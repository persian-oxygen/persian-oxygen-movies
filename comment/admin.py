
from django.contrib import admin

from comment.models import (
    Comment,
    Flag,
    FlagInstance,
    Reaction,
    ReactionInstance,
)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "content_preview",
        "user",
        "status",
        "posted",
        "edited",
        "content_type",
    )
    list_filter = ("status", "posted", "content_type")
    search_fields = ("content", "name", "email")
    list_editable = ("status",)
    readonly_fields = ("posted", "edited")

    @admin.display(description="Comment")
    def content_preview(self, obj):
        return obj.content[:100]


class InlineReactionInstance(admin.TabularInline):
    model = ReactionInstance
    extra = 0
    readonly_fields = (
        "user",
        "reaction",
        "reaction_type",
        "date_reacted",
    )


@admin.register(Reaction)
class ReactionModelAdmin(admin.ModelAdmin):
    list_display = ("comment", "likes", "dislikes")
    readonly_fields = ("comment", "likes", "dislikes")
    search_fields = ("comment__content",)
    inlines = [InlineReactionInstance]


class InlineFlagInstance(admin.TabularInline):
    model = FlagInstance
    extra = 0
    readonly_fields = (
        "user",
        "flag",
        "reason",
        "info",
        "date_flagged",
    )


@admin.register(Flag)
class FlagModelAdmin(admin.ModelAdmin):
    list_display = (
        "comment",
        "moderator",
        "state",
        "count",
        "comment_author",
    )
    readonly_fields = (
        "comment",
        "moderator",
        "state",
        "count",
        "comment_author",
    )
    search_fields = ("comment__content",)
    inlines = [InlineFlagInstance]
