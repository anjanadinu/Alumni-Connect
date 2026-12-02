from django import template
from django.utils.safestring import mark_safe

register = template.Library()

COMPANY_EMBLEMS = {
    'microsoft': {
        'bg': '#00A4EF',
        'badge': 'MS',
        'icon': '''
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="2" y="2" width="9" height="9" fill="#F25022"/>
                <rect x="13" y="2" width="9" height="9" fill="#7FBA00"/>
                <rect x="2" y="13" width="9" height="9" fill="#00A4EF"/>
                <rect x="13" y="13" width="9" height="9" fill="#FFB900"/>
            </svg>
        ''',
        'brand_color': '#0078D4'
    },
    'paytm': {
        'bg': '#002E6E',
        'badge': 'Paytm',
        'icon': '''
            <svg width="30" height="28" viewBox="0 0 40 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect width="40" height="24" rx="4" fill="#002E6E"/>
                <text x="20" y="16" fill="#00BAF2" font-size="11" font-weight="900" font-family="sans-serif" text-anchor="middle">Paytm</text>
            </svg>
        ''',
        'brand_color': '#002E6E'
    },
    'tata': {
        'bg': '#00508F',
        'badge': 'TATA',
        'icon': '''
            <svg width="30" height="28" viewBox="0 0 36 26" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect width="36" height="26" rx="4" fill="#0F3875"/>
                <text x="18" y="17" fill="#FFFFFF" font-size="10" font-weight="800" font-family="sans-serif" letter-spacing="1" text-anchor="middle">TATA</text>
            </svg>
        ''',
        'brand_color': '#00508F'
    },
    'biocon': {
        'bg': '#E6F4EA',
        'badge': 'BIO',
        'icon': '''
            <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
                <circle cx="14" cy="14" r="13" fill="#0B8043"/>
                <path d="M14 6 C10 10 10 18 14 22 C18 18 18 10 14 6 Z" fill="#A8DAB5"/>
                <circle cx="14" cy="14" r="4" fill="#FFFFFF"/>
            </svg>
        ''',
        'brand_color': '#0B8043'
    },
    'infosys': {
        'bg': '#007CC3',
        'badge': 'INFY',
        'icon': '''
            <svg width="32" height="26" viewBox="0 0 38 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect width="38" height="24" rx="4" fill="#007CC3"/>
                <text x="19" y="16" fill="#FFFFFF" font-size="9" font-weight="700" font-family="sans-serif" text-anchor="middle">Infosys</text>
            </svg>
        ''',
        'brand_color': '#007CC3'
    },
    'amazon': {
        'bg': '#232F3E',
        'badge': 'AWS',
        'icon': '''
            <svg width="30" height="28" viewBox="0 0 32 28" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect width="32" height="28" rx="4" fill="#232F3E"/>
                <text x="16" y="15" fill="#FF9900" font-size="10" font-weight="800" font-family="sans-serif" text-anchor="middle">a</text>
                <path d="M9 19 Q16 23 23 19" stroke="#FF9900" stroke-width="2" fill="none"/>
            </svg>
        ''',
        'brand_color': '#FF9900'
    },
    'google': {
        'bg': '#EA4335',
        'badge': 'G',
        'icon': '''
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <circle cx="12" cy="12" r="11" fill="#FFFFFF" stroke="#E2E8F0"/>
                <text x="12" y="17" fill="#4285F4" font-size="14" font-weight="800" font-family="sans-serif" text-anchor="middle">G</text>
            </svg>
        ''',
        'brand_color': '#4285F4'
    }
}

@register.filter(name='company_emblem')
def company_emblem(company_name):
    """
    Returns an HTML emblem badge for the given company.
    If not in the pre-defined list, generates a clean institutional monogram badge.
    """
    if not company_name:
        company_name = "Enterprise"

    name_lower = str(company_name).lower()
    
    # Check matching keyword
    for key, data in COMPANY_EMBLEMS.items():
        if key in name_lower:
            html = f'''
                <div class="company-emblem" style="background: {data.get('bg', '#F1F5F9')}; border: 1px solid rgba(0,0,0,0.08);" title="{company_name}">
                    {data['icon']}
                </div>
            '''
            return mark_safe(html)

    # Fallback Monogram
    words = [w for w in company_name.split() if w]
    initials = "".join([w[0] for w in words[:2]]).upper() or "CO"
    
    html = f'''
        <div class="company-emblem" style="background: var(--navy-primary); color: var(--gold-accent); font-weight: 700; font-size: 0.95rem; display: flex; align-items: center; justify-content: center;" title="{company_name}">
            <span>{initials}</span>
        </div>
    '''
    return mark_safe(html)
