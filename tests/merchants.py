"""Source list for CardWise merchants (~200). Generates the JS array in index.html.
Each entry: id, display name, typical MCC, MCC description, CardWise category, options.
Categories follow the merchant's usual MCC; issuers decide rewards from that code."""
import json, re, sys

D = {  # MCC -> description
 5300:'Wholesale clubs',5310:'Discount stores',5311:'Department stores',5411:'Grocery stores & supermarkets',
 5812:'Eating places & restaurants',5814:'Fast food restaurants',5541:'Service stations',5542:'Automated fuel dispensers',
 5552:'EV charging',5912:'Drug stores & pharmacies',4899:'Cable, satellite & streaming',5815:'Digital goods: media',
 5818:'Digital goods: multi-category',7832:'Motion picture theaters',7922:'Ticket agencies & theatrical producers',
 7996:'Amusement parks & attractions',7929:'Bands, orchestras & entertainers',4121:'Taxicabs & rideshare',
 4111:'Local commuter transport',4112:'Passenger railways',4131:'Bus lines',4784:'Tolls & bridge fees',7523:'Parking lots & garages',
 4511:'Airlines & air carriers',7011:'Hotels & lodging',7512:'Car rental agencies',4722:'Travel agencies',4411:'Cruise lines',
 5999:'Miscellaneous retail',5942:'Book stores',5964:'Direct marketing: catalog',4900:'Utilities: electric, gas, water',
 4814:'Telecommunication services',5200:'Home supply warehouse stores',5732:'Electronics stores',5712:'Furniture stores',
 5251:'Hardware stores',5651:'Family clothing stores',5661:'Shoe stores',5977:'Cosmetic stores',5941:'Sporting goods stores',
 5995:'Pet shops & pet food',5943:'Office supply stores',5945:'Hobby, toy & game stores',7997:'Clubs & fitness centers',
 5816:'Digital goods: games',9402:'Postal services',4215:'Courier services',5331:'Variety stores',5499:'Convenience & specialty food',
 6300:'Insurance',5734:'Computer software stores',5691:"Men's & women's clothing",5655:'Sports & riding apparel stores',
 5994:'News dealers & newsstands',7299:'Miscellaneous personal services',
}
V = {'acc':['Visa'],'brand':'costco','accNote':'Costco U.S. warehouses take only Visa credit cards'}
VG = {'acc':['Visa'],'brand':'costco','accNote':'Costco gas takes only Visa credit cards'}
AMZ = {'brand':'amazon'}

R = [
 # Wholesale & superstores
 ('costco','Costco (warehouse)',5300,'wholesale',V),('costcogas','Costco Gas',5542,'gas',VG),
 ('sams',"Sam's Club",5300,'wholesale'),('samsgas',"Sam's Club Gas",5542,'gas'),('bjs',"BJ's Wholesale Club",5300,'wholesale'),
 ('walmart','Walmart',5310,'superstore'),('target','Target',5310,'superstore'),
 # Supermarkets
 ('wholefoods','Whole Foods Market',5411,'grocery',{'brand':'wholefoods'}),('amazonfresh','Amazon Fresh',5411,'grocery',AMZ),
 ('traderjoes',"Trader Joe's",5411,'grocery'),('safeway','Safeway',5411,'grocery'),('kroger','Kroger',5411,'grocery'),
 ('albertsons','Albertsons',5411,'grocery'),('vons','Vons',5411,'grocery'),('ralphs','Ralphs',5411,'grocery'),
 ('publix','Publix',5411,'grocery'),('heb','H-E-B',5411,'grocery'),('wegmans','Wegmans',5411,'grocery'),
 ('aldi','Aldi',5411,'grocery'),('sprouts','Sprouts Farmers Market',5411,'grocery'),('lucky','Lucky Supermarkets',5411,'grocery'),
 ('stopshop','Stop & Shop',5411,'grocery'),('giant','Giant Food',5411,'grocery'),('harristeeter','Harris Teeter',5411,'grocery'),
 ('hyvee','Hy-Vee',5411,'grocery'),('ranch99','99 Ranch Market',5411,'grocery'),('hmart','H Mart',5411,'grocery'),
 ('foodmaxx','FoodMaxx',5411,'grocery'),('smartfinal','Smart & Final',5411,'grocery'),('nob','Nob Hill Foods',5411,'grocery'),
 # Dining
 ('restaurant','Sit-down restaurant',5812,'dining'),('mcdonalds',"McDonald's",5814,'dining'),('starbucks','Starbucks',5814,'dining'),
 ('chipotle','Chipotle',5814,'dining'),('chickfila','Chick-fil-A',5814,'dining'),('tacobell','Taco Bell',5814,'dining'),
 ('wendys',"Wendy's",5814,'dining'),('burgerking','Burger King',5814,'dining'),('subway','Subway',5814,'dining'),
 ('panera','Panera Bread',5814,'dining'),('dunkin',"Dunkin'",5814,'dining'),('dominos',"Domino's",5814,'dining'),
 ('pizzahut','Pizza Hut',5814,'dining'),('papajohns',"Papa John's",5814,'dining'),('littlecaesars','Little Caesars',5814,'dining'),
 ('pandaexpress','Panda Express',5814,'dining'),('innout','In-N-Out Burger',5814,'dining'),('fiveguys','Five Guys',5814,'dining'),
 ('shakeshack','Shake Shack',5814,'dining'),('sweetgreen','Sweetgreen',5814,'dining'),('cava','Cava',5814,'dining'),
 ('dutchbros','Dutch Bros',5814,'dining'),('peets',"Peet's Coffee",5814,'dining'),('philz','Philz Coffee',5814,'dining'),
 ('bluebottle','Blue Bottle Coffee',5814,'dining'),('jackinthebox','Jack in the Box',5814,'dining'),('popeyes','Popeyes',5814,'dining'),
 ('kfc','KFC',5814,'dining'),('sonic','Sonic Drive-In',5814,'dining'),('canes',"Raising Cane's",5814,'dining'),
 ('wingstop','Wingstop',5814,'dining'),('jerseymikes',"Jersey Mike's",5814,'dining'),('jimmyjohns',"Jimmy John's",5814,'dining'),
 ('timhortons','Tim Hortons',5814,'dining'),('olivegarden','Olive Garden',5812,'dining'),('cheesecake','The Cheesecake Factory',5812,'dining'),
 ('applebees',"Applebee's",5812,'dining'),('chilis',"Chili's",5812,'dining'),('ihop','IHOP',5812,'dining'),('dennys',"Denny's",5812,'dining'),
 ('bww','Buffalo Wild Wings',5812,'dining'),('pfchangs',"P.F. Chang's",5812,'dining'),('texasroadhouse','Texas Roadhouse',5812,'dining'),
 ('davebusters',"Dave & Buster's",5812,'dining'),('doordash','DoorDash',5814,'dining'),('ubereats','Uber Eats',5814,'dining',{'brand':'uber'}),
 ('grubhub','Grubhub',5814,'dining'),('wonder','Wonder',5814,'dining'),('caviar','Caviar',5814,'dining'),
 # Gas & EV
 ('shell','Shell',5541,'gas'),('chevron','Chevron',5541,'gas'),('exxon','Exxon',5541,'gas',{'brand':'exxonmobil'}),('mobil','Mobil',5541,'gas',{'brand':'exxonmobil'}),
 ('bp','BP',5541,'gas'),('arco','ARCO',5541,'gas'),('p76','76',5541,'gas'),('valero','Valero',5541,'gas'),
 ('speedway','Speedway',5541,'gas'),('circlek','Circle K',5541,'gas'),('wawa','Wawa',5541,'gas'),('sheetz','Sheetz',5541,'gas'),
 ('quiktrip','QuikTrip',5541,'gas'),('marathon','Marathon',5541,'gas'),('sunoco','Sunoco',5541,'gas'),
 ('phillips66','Phillips 66',5541,'gas'),('caseys',"Casey's",5541,'gas'),('bucees',"Buc-ee's",5541,'gas'),
 ('tesla','Tesla Supercharger',5552,'ev'),('chargepoint','ChargePoint',5552,'ev',{'brand':'chargepoint'}),('electrifyamerica','Electrify America',5552,'ev'),
 ('evgo','EVgo',5552,'ev'),
 # Drugstores
 ('cvs','CVS Pharmacy',5912,'drugstore'),('walgreens','Walgreens',5912,'drugstore',{'brand':'walgreens'}),('duanereade','Duane Reade',5912,'drugstore',{'brand':'walgreens'}),
 ('amazonpharmacy','Amazon Pharmacy',5912,'drugstore',AMZ),
 # Streaming
 ('netflix','Netflix',4899,'streaming'),('hulu','Hulu',4899,'streaming'),('disneyplus','Disney+',4899,'streaming'),
 ('max','HBO Max',4899,'streaming'),('peacock','Peacock',4899,'streaming'),('paramountplus','Paramount+',4899,'streaming'),
 ('youtubepremium','YouTube Premium',5815,'streaming'),('youtubetv','YouTube TV',4899,'streaming'),('spotify','Spotify',5815,'streaming'),
 ('applemusic','Apple Music',5815,'streaming',{'brand':'apple'}),('appletv','Apple TV+',5815,'streaming',{'brand':'apple'}),('primevideo','Prime Video',5815,'streaming',AMZ),
 ('siriusxm','SiriusXM',4899,'streaming'),('pandora','Pandora',5815,'streaming'),('espnplus','ESPN+',4899,'streaming'),
 # Entertainment
 ('amc','AMC Theatres',7832,'entertainment'),('regal','Regal Cinemas',7832,'entertainment'),('cinemark','Cinemark',7832,'entertainment'),
 ('fandango','Fandango',7832,'entertainment'),('ticketmaster','Ticketmaster',7922,'entertainment'),('livenation','Live Nation',7922,'entertainment'),
 ('stubhub','StubHub',7922,'entertainment'),('viagogo','viagogo',7922,'entertainment'),('seatgeek','SeatGeek',7922,'entertainment'),('disneyland','Disneyland Resort',7996,'entertainment'),
 ('universal','Universal Studios',7996,'entertainment'),('sixflags','Six Flags',7996,'entertainment'),
 # Transit
 ('uber','Uber (rides)',4121,'transit',{'brand':'uber'}),('lyft','Lyft',4121,'transit',{'brand':'lyft'}),('waymo','Waymo',4121,'transit'),('blacklane','Blacklane',4121,'transit'),
 ('caltrain','Caltrain / BART / Clipper',4111,'transit'),('mta','MTA (NYC subway & bus)',4111,'transit'),
 ('amtrak','Amtrak',4112,'transit'),('greyhound','Greyhound',4131,'transit'),('fastrak','FasTrak tolls',4784,'transit'),
 ('ezpass','E-ZPass tolls',4784,'transit'),('parkmobile','ParkMobile',7523,'transit'),('spothero','SpotHero',7523,'transit'),
 # Airlines
 ('united','United Airlines',4511,'airline',{'brand':'united'}),('delta','Delta Air Lines',4511,'airline',{'brand':'delta'}),('american','American Airlines',4511,'airline',{'brand':'american'}),
 ('southwest','Southwest Airlines',4511,'airline',{'brand':'southwest'}),('alaska','Alaska Airlines',4511,'airline'),('jetblue','JetBlue',4511,'airline'),
 ('spirit','Spirit Airlines',4511,'airline'),('frontier','Frontier Airlines',4511,'airline'),('hawaiian','Hawaiian Airlines',4511,'airline'),
 ('aircanada','Air Canada',4511,'airline'),('britishairways','British Airways',4511,'airline'),('lufthansa','Lufthansa',4511,'airline'),
 ('emirates','Emirates',4511,'airline'),('airfrance','Air France',4511,'airline'),('jal','Japan Airlines',4511,'airline'),
 ('ana','ANA (All Nippon Airways)',4511,'airline'),('singapore','Singapore Airlines',4511,'airline'),('cathay','Cathay Pacific',4511,'airline'),
 ('qatar','Qatar Airways',4511,'airline'),('eva','EVA Air',4511,'airline'),('korean','Korean Air',4511,'airline'),
 # Hotels
 ('marriott','Marriott',7011,'hotel',{'brand':'marriott'}),('hilton','Hilton',7011,'hotel',{'brand':'hilton'}),('hyatt','Hyatt',7011,'hotel',{'brand':'hyatt'}),
 ('ihg','IHG / Holiday Inn',7011,'hotel',{'brand':'ihg'}),('wyndham','Wyndham',7011,'hotel'),('choice','Choice Hotels',7011,'hotel'),
 ('bestwestern','Best Western',7011,'hotel'),('fourseasons','Four Seasons',7011,'hotel'),('radisson','Radisson',7011,'hotel'),
 ('accor','Accor (Sofitel, Novotel)',7011,'hotel'),('motel6','Motel 6',7011,'hotel'),
 # Car rental
 ('hertz','Hertz',7512,'car',{'brand':'hertz'}),('enterprise','Enterprise Rent-A-Car',7512,'car'),('avis','Avis',7512,'car'),('budget','Budget',7512,'car'),
 ('national','National Car Rental',7512,'car'),('alamo','Alamo',7512,'car'),('sixt','Sixt',7512,'car'),
 # Other travel
 ('airbnb','Airbnb',4722,'travel',{'brand':'airbnb'}),('vrbo','Vrbo',4722,'travel',{'brand':'vrbo'}),('expedia','Expedia',4722,'travel'),
 ('bookingcom','Booking.com',4722,'travel',{'brand':'bookingcom'}),('priceline','Priceline',4722,'travel'),('hotelscom','Hotels.com',4722,'travel'),
 ('tripcom','Trip.com',4722,'travel'),('carnival','Carnival Cruise Line',4411,'travel'),('royalcaribbean','Royal Caribbean',4411,'travel'),
 ('ncl','Norwegian Cruise Line',4411,'travel'),
 # Online
 ('amazon','Amazon.com',5999,'online',AMZ),('audible','Audible',5942,'online',AMZ),('ebay','eBay',5999,'online'),
 ('etsy','Etsy',5999,'online'),('oura','Oura Ring',5999,'online'),('temu','Temu',5964,'online'),('shein','Shein',5964,'online'),
 # Department stores
 ('macys',"Macy's",5311,'dept'),('nordstrom','Nordstrom',5311,'dept'),('kohls',"Kohl's",5311,'dept'),('jcpenney','JCPenney',5311,'dept'),
 ('dillards',"Dillard's",5311,'dept'),('bloomingdales',"Bloomingdale's",5311,'dept'),('neiman','Neiman Marcus',5311,'dept'),
 ('saks','Saks Fifth Avenue',5311,'dept'),
 # Utilities & phone
 ('att','AT&T',4814,'telecom'),('verizon','Verizon',4814,'telecom'),('tmobile','T-Mobile',4814,'telecom'),
 ('googlefi','Google Fi',4814,'telecom'),('xfinity','Comcast Xfinity',4899,'telecom'),('spectrum','Spectrum',4899,'telecom'),
 ('pge','PG&E',4900,'utilities'),('sce','Southern California Edison',4900,'utilities'),('conedison','Con Edison',4900,'utilities'),
 # Everything else
 ('homedepot','Home Depot',5200,'home'),('lowes',"Lowe's",5200,'home'),('acehardware','Ace Hardware',5251,'home',{'brand':'ace'}),
 ('ikea','IKEA',5712,'home'),('wayfair','Wayfair',5712,'home'),('bestbuy','Best Buy',5732,'electronics'),
 ('apple','Apple Store',5732,'electronics',{'brand':'apple'}),('applecom','Apple.com / App Store',5818,'general',{'brand':'apple'}),('googleplay','Google Play',5818,'general'),
 ('microsoft','Microsoft',5734,'electronics'),('steam','Steam',5816,'general'),('playstation','PlayStation Store',5816,'general'),
 ('nintendo','Nintendo eShop',5816,'general'),('nike','Nike',5661,'general',{'brand':'nike'}),('gap','Gap',5651,'general'),('oldnavy','Old Navy',5651,'general'),
 ('uniqlo','Uniqlo',5651,'general'),('zara','Zara',5691,'general'),('hm','H&M',5651,'general'),('tjmaxx','TJ Maxx',5651,'general'),
 ('marshalls','Marshalls',5651,'general'),('ross','Ross Dress for Less',5651,'general'),('sephora','Sephora',5977,'general'),
 ('ulta','Ulta Beauty',5977,'general'),('dicks',"Dick's Sporting Goods",5941,'general'),('rei','REI',5941,'general'),
 ('petco','Petco',5995,'general'),('petsmart','PetSmart',5995,'general'),('chewy','Chewy',5995,'general'),
 ('staples','Staples',5943,'office'),('officedepot','Office Depot',5943,'office'),('michaels','Michaels',5945,'general'),
 ('barnesnoble','Barnes & Noble',5942,'general'),('dollartree','Dollar Tree',5331,'general'),('dollargeneral','Dollar General',5331,'general'),
 ('seveneleven','7-Eleven',5499,'general'),('equinox','Equinox',7997,'fitness'),('planetfitness','Planet Fitness',7997,'fitness'),
 ('fitness24','24 Hour Fitness',7997,'fitness'),('usps','USPS',9402,'shipping'),('ups','UPS Store',4215,'shipping'),('fedex','FedEx',4215,'shipping'),
 ('geico','GEICO',6300,'general'),('lululemon','lululemon',5655,'general'),('peloton','Peloton',5941,'general'),
 ('clear','CLEAR+',7299,'general'),('nytimes','The New York Times',5994,'general'),('wsj','The Wall Street Journal',5994,'general'),
]

def js():
    out = []
    for r in R:
        id_, n, mcc, cat = r[:4]; o = r[4] if len(r) > 4 else None
        q = lambda t: json.dumps(t) if "'" in t else "'" + t + "'"
        line = f"['{id_}',{q(n)},{mcc},{q(D[mcc])},'{cat}'"
        if o:
            parts = []
            for k, v in o.items():
                parts.append(f"{k}:{json.dumps(v).replace(chr(34), chr(39))}" if isinstance(v, list) else f"{k}:'{v}'")
            line += ",{" + ",".join(parts) + "}"
        out.append(line + "]")
    return ",\n".join(out)

if __name__ == '__main__':
    ids = [r[0] for r in R]
    assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    assert all(re.fullmatch(r'[a-z0-9]+', i) for i in ids), [i for i in ids if not re.fullmatch(r'[a-z0-9]+', i)]
    print(len(R), file=sys.stderr)
    print(js())
