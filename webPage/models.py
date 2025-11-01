import re
from datetime import datetime

import requests
from django.db import models
from django_ckeditor_5.fields import CKEditor5Field


# Create your models here.
class OCRAMember(models.Model):
    name = models.CharField(max_length=40, default="", verbose_name="Name")
    about_me = models.TextField(verbose_name="About Me", default="")
    profile_photo = models.ImageField(upload_to="images/", verbose_name="Profile Photo", default=None)

    def __str__(self):
        return self.name


class OCRAEvent(models.Model):
    name = models.CharField(max_length=40, default="", verbose_name="Event Name")
    planned_date = models.DateField(default=datetime.today(), verbose_name="Planned Date")
    budget = models.FloatField(default=0, verbose_name="Budget ($)")
    event_description = CKEditor5Field(verbose_name='Event Description', config_name='extends', default="")
    thumbnail = models.ImageField(upload_to="images/", verbose_name="Preview Image", null=True, blank=True)
    occurred_yet = models.BooleanField(default=False)
    # organizer_choices = {"OM": "Ocra Internal",
    #                      "BB": "Braeburn Council",
    #                      "BT": "Bartlett Council",
    #                      "RC": "Ritsumaiken Council",
    #                      "RA": "RAs",
    #                      "OT": "Other"}
    # event_organizer = models.CharField(max_length=2, choices=organizer_choices, default="OM")
    event_organizer = models.ForeignKey("EventHost", on_delete=models.SET_NULL, null=True)

    class Meta:
        unique_together = [['name']]
        ordering = ['-budget']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        EventHost.calculate_sums()


class MeetingMinute(models.Model):
    source_file = models.FileField(upload_to='minutes/', default=None)
    text_source = models.TextField(default="")
    name = models.CharField(max_length=40, default="")

    class Meta:
        unique_together = [['source_file']]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        name = re.search("/([^./]+)\\.", self.source_file.name).group(1)
        self.name = name
        file = requests.get(self.source_file.url)
        file.encoding = 'utf-8'
        self.text_source = file.text
        super().save(*args, **kwargs)


class EventHost(models.Model):
    name = models.CharField(max_length=40, default="", verbose_name="Event Host")
    total_cost = models.FloatField(default=0, verbose_name="Hoster expenses")
    color = models.CharField(max_length=7, default="#000000")

    def __str__(self):
        return self.name

    @staticmethod
    def calculate_sums():
        for event_host in EventHost.objects.all():
            cost = sum(map(lambda item: item.budget,
                           (OCRAEvent.objects.filter(occurred_yet=True, event_organizer_id=event_host.id))))
            event_host.total_cost = cost
            event_host.save()
        for event in OCRAEvent.objects.all():
            print(event.name)
