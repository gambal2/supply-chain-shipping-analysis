# US Candy Supply Chain Analysis

A candy distributor ships from five factories to customers all over the US. I mapped 2,288 of its 2024 shipping paths to see which customers sit within 250 miles of the factory that supplies them. Only 77 do.

[View the project page](https://gambal2.github.io/supply-chain-shipping-analysis/)

![Project page title screen](screenshots/1-title.png)

## The project

The Sugar Wagon is a fictional candy distributor from Maven Analytics' Supply Chain Shipping guided project. Leadership wants to cut shipping costs, so the job was to look at where orders ship from, where they end up, and which customers matter most.

I worked in Python, with pandas for the data, Plotly for the maps and ipywidgets for the interactive dashboard. The data came as five files: 10,194 rows of sales, plus products, factories, sales targets and US zip codes.

Most candy travels a long way. The average path is 1,245 miles, and only 3.4% of paths fall within 250 miles of the factory. You'd need a 1,000 mile radius to reach about half.

Sales finished 2024 at $46,968, which is 4.4% over target, but chocolate did nearly all of that work. Sugar sold $117 against a $15,000 target.

## Objective 1: Model the data to join tables for analysis

![Data model linking five tables](screenshots/4-data-model.png)

1. **Join sales to US zip codes.** I read postal codes as text so the ones starting with zero survived, then used a left join. All 10,194 rows came through. The 200 without a match are Canadian orders, which the zip file doesn't cover.
2. **Relate products and factories.** Product ID links each sale to a product, and each product to the factory that makes it. The two files disagreed on one candy: Fizzy Lifting Drinks is Sugar in sales but Other in products. I went with the products table.
3. **Add targets as a second fact table.** Targets has one row per division, so joining it straight to the order rows would repeat each target thousands of times. I totalled sales by division first, then compared the two.
4. **Profile the factories and prices.** Lot's O' Nuts and Wicked Choccy's make all the chocolate and bring in 92% of 2024 sales. This is also where I found that every order "ships" at least 2,000 days after it was placed, so I left delivery times out of the analysis.

## Objective 2: Build a geospatial map to visualize shipping routes

![Map of factories, 250 mile buffers and customer lines](screenshots/5-shipping-map.png)

1. **Create the location points.** Each customer is placed by the coordinates of their zip code, and each factory by its own.
2. **Measure the distance.** I calculated the straight-line miles between each customer and the factory supplying them. Road miles will be longer.
3. **Draw a buffer around each factory.** The radius is a setting you can change. It starts at 250 miles, the figure in the course's example dashboard, because the brief doesn't give one.
4. **Filter by distance.** A true or false check decides whether a customer is inside the radius, and only the matching factory-to-customer lines are drawn.
5. **Layer the map.** Buffers go at the bottom, then the shipping lines, then customers, with factories on top.

## Objective 3: Calculate customer metrics and performance against targets

![Dashboard with sales against target, map and radius control](screenshots/3-dashboard.png)

1. **Rank customers by 2024 sales.** Only customers inside the radius are ranked, and ties share a rank.
2. **Build the rank table.** It shows rank, customer, factory, distance, orders, units and sales for each path.
3. **Rank at the right level.** One customer can buy from several factories, so I ranked each customer and factory pair separately. Ranking customers alone would hide which factory earned the money.
4. **Compare sales with target.** Chocolate finished 60.7% over, Other 15.7% over, and Sugar 99.2% under.
5. **Put it together in a dashboard.** Change the radius or the factory and the map and ranking update together.

## The final question

Which customer and factory path is ranked #1 on sales?

**140326 / Secret Factory.** One order of nine Lickable Wallpapers to Chicago, worth $180, shipped 155 miles.

I got this wrong the first time. I had ranked every customer in the country, which put 164756 / Secret Factory on top with $220. That customer is 693 miles from the factory. Once the radius applied to the ranking as well as the map, the answer changed.

## Files

- `index.html`: the project page and interactive dashboard
- `candy_shipping_analysis.ipynb`: the full analysis in Python
- `build_model.py`: builds the joined tables as a SQLite database, `candy_model.db`
- `MODEL_AND_PROFILE.md`: notes on the data model and what I found while profiling
- `*.csv`: the source data and its data dictionary

To run the notebook, keep it in the same folder as the CSV files and install `pandas`, `plotly` and `ipywidgets`.

## Credits

Data and project brief from [Maven Analytics](https://mavenanalytics.io/), US Candy Distributor dataset.
