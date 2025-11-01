from django.http import HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string

from .models import OCRAMember, OCRAEvent, MeetingMinute, EventHost


# Create your views here.

def produce_event_html(events):
    events_to_pass = events
    if events[1] is None:
        events_to_pass = events[:1]
    elif events[2] is None:
        events_to_pass = events[:2]
    context = {"events": events_to_pass}
    to_return = render_to_string('EventTemplate.html', context=context)
    print(to_return)
    return to_return


def budget_page(request):
    host_list = EventHost.objects.all()
    chart_context = {'labels': list(map(lambda item: item.name, host_list)),
                     'data': list(map(lambda item: item.total_cost, host_list)),
                     'colors': list(map(lambda item: item.color, host_list))}
    chart = render_to_string('ChartEmbed.html', context=chart_context)
    print(chart)
    context = {'chart': chart, 'items': [{"name": item.name,
                                          "budget": f'{item.budget:.2f}',
                                          "organizer": item.event_organizer.name}
                                         for item in OCRAEvent.objects.filter(occurred_yet=True)],
               }
    return render(request, 'BudgetPage.html', context=context)


def event_page(request, event_name):
    item = OCRAEvent.objects.get(name=event_name)
    if item == OCRAEvent.DoesNotExist:
        return HttpResponse("event does not exist")
    else:
        context = {'event': item}
        return render(request, 'EventPage.html', context=context)


def event(request):
    o_list = list(OCRAEvent.objects.filter(occurred_yet=True))
    p_list = list(OCRAEvent.objects.filter(occurred_yet=False))

    occurred_events = [produce_event_html([o_list[i],
                                           o_list[i + 1] if i + 1 < len(o_list) else None,
                                           o_list[i + 2] if i + 2 < len(o_list) else None])
                       for i in range(0, len(o_list), 3)]
    planned_events = [produce_event_html([p_list[i],
                                          p_list[i + 1] if i + 1 < len(p_list) else None,
                                          p_list[i + 2] if i + 2 < len(p_list) else None])
                      for i in range(0, len(p_list), 3)]

    context = {"occurred_events": occurred_events,
               "planned_events": planned_events,
               "occurred_panel_count": len(occurred_events),
               "planned_panel_count": len(planned_events)}
    print(context['occurred_panel_count'])
    return render(request, 'Events.html', context=context)


def home(request):
    return render(request, 'HomePage.html', context=None)


def council_members(request):
    context = {"members": list(OCRAMember.objects.all())}
    return render(request, 'PeoplePage.html', context=context)


def meeting_minutes_page(request):
    context = {'minute_paths': MeetingMinute.objects.all()}
    return render(request, 'Minutes.html', context=context)


def minute(request, minute_name):
    text_source = MeetingMinute.objects.get(name=minute_name)
    context = {'minute': text_source.text_source if text_source is not MeetingMinute.DoesNotExist else None}
    print("Hello World")
    if context['minute'] is None:
        return HttpResponse(f"{minute_name} is not a valid minute")
    return render(request, 'MinuteView.html', context=context)


def contact_page(request):
    return render(request, 'ContactUs.html')

def load_minute(minute):
    with open(minute.source_file.path, 'r', encoding='utf-8') as file:
        minute.text_source = file.read()
        minute.save()
        file.close()
        print("Updating File sources")
        print(minute.text_source)
