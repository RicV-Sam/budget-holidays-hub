"""Build the four distinct Spain planning briefs; no live-price assumptions."""
from pathlib import Path
import html
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BRIEFS = {
    "cheap-holidays-spain-june": {
        "title": "Spain Holidays in June: Dates, Facilities and Total Cost",
        "description": "Plan a June Spain holiday: compare exact dates, check pools and transfers, and price the whole trip without assuming early June is always cheapest.",
        "answer": "Price the June dates you can actually travel. Early June is a comparison option, not a guaranteed cheapest week. Check the exact resort, pool opening dates and flight times before choosing a lower headline fare.",
        "body": """
<h2>Build a June date comparison</h2>
<p>Use one resort and room type for the first comparison. Price the same number of nights on your preferred departure date, then a few days either side if you are flexible. Record when each quote was collected. June, July and September quotes are different trips; label them as date alternatives rather than claiming a saving on the same holiday.</p>
<ol><li>Record the calendar year, dates and the actual school or work commitments for your party.</li><li>Keep the departure airport, party, bags, room and meals constant while testing dates.</li><li>Compare flight arrival and departure times: a cheaper late arrival can still require an extra transfer or meal.</li><li>Check the hotel's own June opening information for pools, restaurants and children's facilities. A pool being open does not establish that it is heated.</li></ol>
<h2>Choose a base before choosing a fare</h2>
<p>For a Costa Blanca comparison, price the complete airport-to-hotel journey for the address you are considering. For a Costa del Sol stay, check whether your hotel is actually convenient for the rail or bus stop. For an island stay, include the airport transfer and any planned inter-island travel. These are planning checks, not a ranking of the cheapest areas.</p>
<h2>June weather and facilities</h2>
<p>Do not treat a country-wide temperature or a photograph as a promise of beach or pool conditions. Use the <a href="https://www.aemet.es/en/eltiempo/prediccion/municipios" rel="noopener noreferrer">AEMET municipal forecast</a> for your destination near departure. Before paying, ask the property about air conditioning, pool heating, shade and the services operating during your actual dates.</p>
<h2>Questions before booking</h2>
<h3>Is June always cheaper than September?</h3><p>No universal comparison is established here. Collect both quotes with matching nights and inclusions, and compare the payable total and conditions.</p>
<h3>How far ahead should I book?</h3><p>There is no supported fixed booking window for your route. Track complete prices, set a budget and check cancellation terms; use our <a href="/guides/cheapest-time-to-book-flights-uk/">flight-booking method</a>.</p>
""",
    },
    "cheap-holidays-spain-september": {
        "title": "Spain in September: Compare Dates and Seasonal Facilities",
        "description": "Compare September Spain holidays with exact dates, seasonal hotel services, transfer options and complete quotes. No guaranteed discounts or weather.",
        "answer": "Check what is still operating on your September dates before comparing price. A lower quote is useful only if the pool, transport, meals and activities you want are available. This guide does not establish a fixed discount against August.",
        "body": """
<h2>Early and late September are separate searches</h2>
<p>Keep the year and departure date on your worksheet. Compare early and late September with the same nights, board, baggage and room. If flights or hotel services differ, record the difference beside the price rather than calling them identical deals.</p>
<h2>Check the seasonal service dates</h2>
<ul><li><strong>Hotel:</strong> ask for the opening dates and hours of the pools, kids' club, restaurants and entertainment you plan to use.</li><li><strong>Transfers:</strong> check the timetable for your actual arrival and return, including any late-night alternative.</li><li><strong>Local plans:</strong> verify boat trips, attractions and public transport with the operator. An August timetable is not evidence for a late-September journey.</li><li><strong>Food:</strong> ask which meals and drinks are included. A closed buffet or restaurant can change the cost of the trip.</li></ul>
<h2>Match the coast or island to your priorities</h2>
<p>Shortlist a walkable resort if you want to avoid hiring a car, and check the real hotel-to-beach route. For a quieter base, price the extra journeys to restaurants and activities. Mainland and island options should be compared on complete travel cost and practical fit, not a claimed national price order.</p>
<h2>Weather is a planning uncertainty</h2>
<p>September conditions vary across Spain and from year to year. Consult the <a href="https://www.aemet.es/en/eltiempo/prediccion/municipios" rel="noopener noreferrer">official municipal forecast</a> near travel. Ask about pool heating and an indoor or wet-weather alternative; warm sea or guaranteed sunshine is not included in a booking price.</p>
<h2>Questions before booking</h2>
<h3>Will September save 12–25% against August?</h3><p>We have no matched quote dataset supporting that percentage. Compare current quotes for the same party and inclusions, with the dates clearly labelled as alternatives.</p>
<h3>Is late September better value?</h3><p>Only if the complete price and available services suit your plans. Check seasonal closing dates before selecting a cheaper option.</p>
""",
    },
    "cheap-family-holidays-spain": {
        "title": "Family Holidays in Spain: Rooms, Child Ages and Total Cost",
        "description": "Compare Spain family holidays using exact child ages, room occupancy, meals, baggage and transfers. Price apartments and packages on the same basis.",
        "answer": "Enter every child's age on the travel date and compare the same occupancy, bags, meals and transfers. A family apartment and an all-inclusive package can each be the better fit; neither is automatically cheaper.",
        "body": """
<h2>Start with a room that works for the family</h2>
<p>Record adults, children and their ages at travel. Check the property's maximum occupancy and the actual beds provided: a family-room label does not establish separate bedrooms. Confirm cot availability, any extra charge, balcony access, lift access and room location directly with the property where relevant.</p>
<h2>Apartment or all-inclusive: compare what you will use</h2>
<p>For self-catering, confirm the cooking equipment, fridge, supermarket route and whether you intend to cook. For all-inclusive, list the included meals, snacks, drinks and serving hours. Add meals needed on arrival and departure and those eaten away from the hotel. The same meal must not appear in both a package total and an extra food allowance.</p>
<h2>Compare family travel rather than adult headline prices</h2>
<ul><li>Use an airline or package quote for the whole party. Do not multiply an adult promotional price or apply an assumed child discount.</li><li>Check the airline's own baggage, pushchair and seating terms before paying.</li><li>Obtain a transfer quote for the complete party and luggage; ask the operator about any child-seat requirement and availability.</li><li>Check your school's published holiday dates, and price the departure-airport journey and parking as well as the flights.</li><li>Record total door-to-door time separately from money. A late arrival or long transfer may outweigh a small saving for your family.</li></ul>
<h2>Choose the base around daily routines</h2>
<p>Compare the walk to the beach, groceries and evening meals on a map, then confirm difficult details with the hotel. For a child who naps, room access and shade can matter more than the number of advertised attractions. Ask for the age limits, booking requirements and seasonal dates of children's facilities instead of treating a kids' club as guaranteed childcare.</p>
<h2>Questions before booking</h2>
<h3>Does the calculator discount children?</h3><p>No. Enter a real whole-party quote or the actual relevant unit price. Its equal per-person split is a budgeting average, not the fare each child will pay.</p>
<h3>Is a kitchen always cheaper than all-inclusive?</h3><p>No. Compare what you will actually buy and use, including transport to shops, meals out and any mandatory extras.</p>
""",
    },
    "cheapest-places-to-holiday-in-spain": {
        "title": "Cheapest Places in Spain: Build a Like-for-Like Shortlist",
        "description": "Find the lowest complete Spain quote for your trip. Compare coast, island and city stays with matching nights, transport, rooms and meals.",
        "answer": "There is no verified resort price ranking on this page. Find the cheapest suitable place for your trip by comparing complete current quotes for the same dates, party, nights, room and board.",
        "body": """
<h2>Compare places that can deliver the same trip</h2>
<p>A three-night city break and a seven-night beach holiday answer different questions. Set your trip length and main activity first. Keep dates, departure airport, bags, rooms and meals fixed while comparing two or three suitable bases.</p>
<h2>A Spain shortlist by practical decision</h2>
<ul><li><strong>Alicante or Benidorm:</strong> compare a city base with a resort base, using each hotel's actual airport-transfer and beach journey.</li><li><strong>Salou or Cambrils:</strong> check the flight airport and complete transfer; do not assume every quote uses the same arrival point.</li><li><strong>A Costa de Almería stay:</strong> price transport for the exact property, including trips you expect to make outside the resort.</li><li><strong>An island alternative:</strong> include airport transfers, any car hire and the hotel services you need on the travel dates.</li></ul>
<p>This is an editorial search shortlist, not an ordered list of cheapest resorts or a comparison based on collected hotel prices.</p>
<h2>Calculate the payable total</h2>
<p>Add flights or package, required baggage, room costs for all paid nights, transfers, local journeys, additional meals, activities and mandatory extras. Keep a missing tax or transfer quote marked unknown. Only call one option cheaper when both totals include the same requirements.</p>
<h2>Test dates after testing places</h2>
<p>Once you have suitable bases, repeat the comparison for alternative dates you can travel. Change one factor at a time. A different airport or longer stay may reduce a headline fare while adding ground costs or travel time.</p>
<h2>Questions before booking</h2>
<h3>Is Costa Blanca always cheapest?</h3><p>No such universal result is established here. Your departure airport, dates and required room can change the outcome.</p>
<h3>Can I compare a city break with a beach week?</h3><p>You can compare them as different holiday choices, but keep their different durations and activities visible. Do not present the difference as a saving on an identical trip.</p>
""",
    },
}


def build():
    for slug, brief in BRIEFS.items():
        path = ROOT / 'guides' / slug / 'index.html'
        source = path.read_text(encoding='utf-8')
        source = re.sub(r'<title>.*?</title>', '<title>' + brief['title'] + '</title>', source, flags=re.S)
        for attr, key in [('name','description'),('property','og:description'),('name','twitter:description'),('property','og:title'),('name','twitter:title')]:
            value = brief['description'] if 'description' in key else brief['title']
            source = re.sub(r'(<meta '+attr+'="'+key+r'" content=")[^"]*("/?>)', lambda m: m[1]+html.escape(value,quote=True)+m[2], source)
        def schema(m):
            value = json.loads(m[1])
            if value.get('@type') == 'Article':
                value.update(headline=brief['title'],description=brief['description'],dateModified='2026-10-17')
            return '<script type="application/ld+json">\n'+json.dumps(value,ensure_ascii=False,indent=2)+'\n</script>'
        source = re.sub(r'<script type="application/ld\+json">\s*(.*?)</script>', schema, source, flags=re.S)
        links = '\n'.join('<li><a href="/guides/'+other+'/">'+html.escape(item['title'])+'</a></li>' for other,item in BRIEFS.items() if other != slug)
        body = '<h1>'+brief['title']+'</h1>\n<p class="meta">Last updated: <time datetime="2026-10-17">17 October 2026</time> · Editorial planning checklist</p>\n<div class="key-takeaways"><h2>The short answer</h2><p>'+brief['answer']+'</p></div>\n'+brief['body']+'''\n<h2>Use your quotes, then compare</h2>
<p>Use the <a href="/calculator/">trip-cost calculator and two-quote comparison</a> or <a href="/planner/">print the planning worksheet</a>. Enter room costs per night and food costs per person per day separately; days and paid nights can differ.</p>
<h2>Choose the next planning step</h2><ul><li><a href="/guides/cheap-holidays-spain-from-uk/">Spain: complete package and DIY comparison</a></li>'''+links+'''</ul>
<h2>Official checks before you travel</h2>
<p>For a full British citizen passport, read <a href="https://www.gov.uk/foreign-travel-advice/spain/entry-requirements" rel="noopener noreferrer">GOV.UK Spain entry requirements</a>; other nationalities must check their own requirements. Use <a href="https://www.aemet.es/en/eltiempo/prediccion/municipios" rel="noopener noreferrer">AEMET's destination forecasts</a> close to travel. Sources checked 17 October 2026; neither source establishes holiday prices or hotel facilities.</p>
<a class="back-link" href="/guides/"><span aria-hidden="true">←</span> Back to all Budget Holiday Guides</a>'''
        source = re.sub(r'(<article class="card">).*?(</article>)',lambda m:m[1]+'\n'+body+'\n'+m[2],source,flags=re.S)
        path.write_text(source,encoding='utf-8',newline='\n')


if __name__ == '__main__':
    build()
