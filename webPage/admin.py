from django.contrib import admin
from django_ckeditor_5.widgets import CKEditor5Widget

from .models import *


# Register your models here.
@admin.register(OCRAEvent)
class OCRAEventAdmin(admin.ModelAdmin):
    pass


@admin.register(OCRAMember)
class OCRAMemberAdmin(admin.ModelAdmin):
    pass


@admin.register(MeetingMinute)
class MeetingMinuteAdmin(admin.ModelAdmin):
    readonly_fields = ['text_source', 'name']


@admin.register(EventHost)
class EventHostAdmin(admin.ModelAdmin):
    readonly_fields = ['total_cost']
