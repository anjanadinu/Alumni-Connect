from django import template
from django.templatetags.static import static

register = template.Library()

@register.filter(name='event_image')
def event_image(event_title):
    """Returns the appropriate aesthetic illustration path for an event."""
    title_lower = str(event_title).lower() if event_title else ''
    if 'gala' in title_lower or 'jubilee' in title_lower or 'reunion' in title_lower:
        return static('images/event-gala.svg')
    elif 'ai' in title_lower or 'cloud' in title_lower or 'software' in title_lower:
        return static('images/event-ai.svg')
    elif 'startup' in title_lower or 'pitch' in title_lower or 'entrepreneur' in title_lower:
        return static('images/event-startup.svg')
    elif 'ev' in title_lower or 'semiconductor' in title_lower or 'manufacturing' in title_lower:
        return static('images/event-tech.svg')
    return static('images/campus-hero.svg')

@register.filter(name='story_image')
def story_image(story_title):
    """Returns the appropriate illustration path for a success story if photo is absent."""
    title_lower = str(story_title).lower() if story_title else ''
    if 'cloud' in title_lower or 'code' in title_lower or 'computer' in title_lower:
        return static('images/story-cloud.svg')
    elif 'fintech' in title_lower or 'business' in title_lower or 'market' in title_lower:
        return static('images/story-fintech.svg')
    return static('images/campus-library.svg')
