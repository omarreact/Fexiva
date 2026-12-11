"""Which free (Pexels licence) photo goes on which page. Ids are Pexels photo ids; files are made by photos.py."""
ALT = {
 12955791: 'Forex currency rates and candlestick charts on an illuminated trading board',
 12960362: 'Live currency exchange rates for USD, EUR and GBP on a display board',
 5831339: 'Trader pointing at a price chart on a trading monitor',
 5831511: 'Candlestick chart with trend lines on a trading screen',
 5833750: 'Dual monitors showing forex price charts at a trading desk',
 5831666: 'Trading chart open on a laptop at a desk',
 5833757: 'Analyst pointing at charts on multiple trading screens',
 4960438: 'Trading platform with order panel, balances and price chart',
 7947742: 'Market report with a price chart on screen',
 6466141: 'Server racks and cabling inside a data centre',
 4597280: 'Row of server cabinets in a secure data centre',
 1624895: 'Fibre-optic network cables connected in a server room',
 5092815: 'Workstation beside server racks in a data centre',
 1181406: 'Team meeting in a bright modern conference room',
 1181396: 'Business team discussing a project in a conference room',
 3184356: 'Colleagues collaborating at desks in a modern office',
 3184319: 'Overhead view of a team working at a table with laptops',
 3183126: 'Team reviewing a global analytics dashboard on a laptop',
 3183145: 'Colleagues going through reports and charts around a laptop',
 669621: 'Hand pointing at business charts on a desk beside a laptop',
 5862280: 'Team reviewing charts and reports in a marketing session',
 3182786: 'Business partners shaking hands over coffee',
 8062306: 'Two colleagues reviewing documents and a laptop together',
 7433869: 'Team reviewing financial documents at a meeting table',
 2988232: 'Customer paying by card at a payment terminal',
 4968634: 'Card payment being made at a point-of-sale terminal',
 8190832: 'Two professionals in a serious business conversation',
}
# path -> (hero_id, band_id)   (band is the wide photo inserted after the first content section)
PAGES = {
 '/about-us/': (1181406, 3182786), '/about-us/why-choose-us/': (3182786, 5833750), '/about-us/testimonials/': (1181396, 3184356),
 '/forex-white-label/': (12955791, 3183126), '/forex-white-label/mt4-white-label/': (5833750, 4960438), '/forex-white-label/mt5-white-label/': (4960438, 5831666),
 '/forex-white-label/pricing/': (8062306, 3182786), '/forex-white-label/vs-grey-label/': (3183145, 12955791),
 '/forex-grey-label/': (5833750, 12960362), '/forex-grey-label/mt4-grey-label/': (5831666, 5831339), '/forex-grey-label/mt5-grey-label/': (4960438, 5833757),
 '/forex-grey-label/pricing/': (5831339, 8062306), '/forex-grey-label/upgrade-to-admin/': (6466141, 3183126),
 '/mt-admin-license/': (4597280, 6466141), '/mt-admin-license/mt4-admin/': (6466141, 5831339), '/mt-admin-license/mt5-admin/': (1624895, 4960438),
 '/forex-broker-turnkey/': (3184356, 6466141), '/forex-broker-turnkey/packages/': (8062306, 3184319), '/forex-broker-turnkey/how-it-works/': (3184319, 1181406),
 '/forex-liquidity/': (12960362, 5831511), '/forex-liquidity/a-book-b-book/': (5831511, 12955791), '/forex-liquidity/liquidity-bridge/': (1624895, 12960362),
 '/forex-liquidity/prime-of-prime/': (5833757, 12960362),
 '/forex-crm/': (3183126, 669621), '/forex-crm/traders-room/': (5831666, 3183126), '/forex-crm/ib-portal/': (3182786, 1181396), '/forex-crm/back-office/': (669621, 5862280),
 '/forex-crm/kyc/': (7433869, 8062306), '/forex-crm/payments-automation/': (2988232, 4968634),
 '/trading-platforms/': (4960438, 5833750), '/trading-platforms/web-trader/': (5831666, 4960438), '/trading-platforms/mobile-app/': (5833757, 5831511),
 '/trading-platforms/desktop/': (5833750, 5831339),
 '/forex-company-license/': (1181396, 8062306), '/forex-company-license/company-formation/': (8062306, 3182786),
 '/forex-company-license/license-options/': (7433869, 1181396), '/forex-company-license/bank-merchant-account/': (2988232, 4968634),
 '/branding-marketing/': (3184356, 5862280), '/branding-marketing/website-design/': (3184319, 3183126), '/branding-marketing/brand-identity/': (1181396, 3184356),
 '/branding-marketing/forex-marketing/': (5862280, 669621), '/branding-marketing/ib-marketing/': (3183145, 3182786),
 '/tools-for-brokers/': (6466141, 669621), '/tools-for-brokers/mt-plugins/': (4960438, 6466141), '/tools-for-brokers/risk-management/': (5831339, 7947742),
 '/tools-for-brokers/payment-gateways/': (2988232, 4968634), '/tools-for-brokers/reports/': (669621, 7947742), '/tools-for-brokers/copy-trading/': (5833757, 5831666),
 '/blog/': (7947742, 5833757), '/pricing/': (3184319, 3182786), '/get-quote/': (3182786, 5831511), '/faq/': (8190832, 1181396), '/contact/': (8190832, 3182786),
 '/privacy-policy/': (6466141, None), '/terms-and-conditions/': (7433869, None), '/risk-disclosure/': (5831511, None),
}

# photo pools: ids used (in order, skipping the hero photo) for the side panels, card backgrounds and CTA of a page
_TRADE = [5833750, 4960438, 5831666, 5833757, 5831339, 5831511]
_FX = [12955791, 12960362, 5831511, 7947742]
_INFRA = [6466141, 4597280, 1624895, 5092815]
_TEAM = [1181406, 1181396, 3184356, 3184319, 3183145]
_DATA = [3183126, 669621, 5862280, 3183145]
_DEAL = [3182786, 8062306, 7433869, 8190832]
_PAY = [2988232, 4968634]
POOLS = {
 '/': _FX + _INFRA[:1] + _TEAM[:1] + _TRADE[:2] + _PAY[:1], '/about-us/': _TEAM + _DEAL, '/forex-white-label/': _TRADE[:3] + _DATA[:1] + _DEAL[:1] + _FX[:1],
 '/forex-grey-label/': _TRADE[:3] + _FX[:2] + _DATA[:1], '/mt-admin-license/': _INFRA + _TRADE[:2], '/forex-broker-turnkey/': _TEAM[:2] + _INFRA[:1] + _DATA[:1] + _DEAL[:1],
 '/forex-liquidity/': _FX + _TRADE[:2] + _INFRA[:1], '/forex-crm/': _DATA + _DEAL[:2] + _PAY[:1], '/trading-platforms/': _TRADE + _INFRA[:1],
 '/forex-company-license/': _DEAL + _PAY[:1] + _TEAM[:1], '/branding-marketing/': _TEAM[2:] + _DATA[:3], '/tools-for-brokers/': _INFRA[:1] + _DATA[:2] + _PAY[:1] + _TRADE[:2],
 '/blog/': _TRADE[3:] + _FX[3:] + _TEAM[:1], '/pricing/': _DEAL[:2] + _DATA[:1] + _FX[:1], '/get-quote/': _DEAL + _TEAM[:1], '/faq/': _TEAM[:2] + _DEAL[:1] + _INFRA[:1],
 '/contact/': _DEAL + _TEAM[:1], '/privacy-policy/': _INFRA, '/terms-and-conditions/': _DEAL, '/risk-disclosure/': _TRADE[:3],
}
# diagrams per page prefix (cycled in the visual column between photos)
DIAGRAMS = {
 '/': ['hub', 'flow', 'candles'], '/about-us/': ['flow'], '/forex-white-label/': ['stack', 'flow'], '/forex-grey-label/': ['stack', 'flow'],
 '/mt-admin-license/': ['hub', 'stack'], '/forex-broker-turnkey/': ['flow', 'stack', 'hub'], '/forex-liquidity/': ['liquidity', 'candles'],
 '/forex-crm/': ['hub', 'stack'], '/trading-platforms/': ['candles', 'hub'], '/forex-company-license/': ['flow'], '/branding-marketing/': ['stack', 'hub'],
 '/tools-for-brokers/': ['hub', 'stack'], '/pricing/': ['stack'], '/get-quote/': ['flow'], '/blog/': ['candles'], '/faq/': ['hub'],
}
CHIPS = {
 '/': ['MT4 and MT5', 'CRM and TradeRoom', 'Liquidity bridge'], '/about-us/': ['Built by brokers', 'Support team'], '/forex-white-label/': ['Your brand', 'Own configuration'],
 '/forex-grey-label/': ['Fast start', 'Shared server'], '/mt-admin-license/': ['Manager access', 'Own server'], '/forex-broker-turnkey/': ['Tech + licence', 'Launch support'],
 '/forex-liquidity/': ['A-book', 'B-book', 'Bridge'], '/forex-crm/': ['KYC', 'Back office', 'IB portal'], '/trading-platforms/': ['Web', 'Mobile', 'Desktop'],
 '/forex-company-license/': ['Company setup', 'Licence options'], '/branding-marketing/': ['Brand identity', 'Website'], '/tools-for-brokers/': ['Plugins', 'Reports', 'Risk'],
}
def prefix_get(table, path, default=None):
    best = None
    for k in table:
        if path == k or (k != '/' and path.startswith(k)): 
            if best is None or len(k) > len(best): best = k
    return table[best] if best else default
