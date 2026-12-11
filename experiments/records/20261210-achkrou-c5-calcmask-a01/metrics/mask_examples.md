# Inline-result mask audit examples

## metamathqa_full

- `decimal` row 10941: 'Milton the mouse eats 1/100 as much as Greta the goose eats per day, so Milton eats 2/100 = [[0.02]] pounds of food per day.' -> masked tokens ['0', '.', '02']
- `decimal` row 14597: 'If Rob initially planned to spend three hours reading, but ends up spending only three-quarters of that time, then he spends 3 * 3/4 = [[2.25]] hours reading.' -> masked tokens ['2', '.', '25']
- `decimal` row 32804: 'If Gretchen can only carry 3 objects at a time, she will need to make 17/3 = [[5.67]] trips.' -> masked tokens ['5', '.', '67']
- `money` row 0: 'If three shirts cost $15 each, then the total cost of these three shirts is 3 * $15 = [[$45]]' -> masked tokens ['45']
- `money` row 0: 'If the total cost of five shirts is $85, then the cost of the remaining two shirts is $85 - $45 = [[$40]]' -> masked tokens ['40']
- `money` row 0: 'Since the remaining two shirts are of equal value, the cost of one of the remaining shirts is $40 / 2 = [[$20]]' -> masked tokens ['20']
- `percent` row 40087: 'He gets a 15% discount, which means he pays 100% - 15% = [[85%]] of the original price.' -> masked tokens ['85', '%']
- `percent` row 69239: 'Mo has $40, so he will spend $36/$40 x 100% = [[90%]] of his money on Valentine cards.' -> masked tokens ['90', '%']
- `percent` row 116613: 'To convert this to a percentage, we multiply by 100, so the probability is 0.25 * 100 = [[25%]].' -> masked tokens ['25']
- `chained` row 14581: 'If there are currently 15 swans, after 5 doublings, there will be 15 * 2 * 2 * 2 * 2 * 2 = [[15]] * 32 = 480 swans in the pond.' -> masked tokens ['15']
- `chained` row 14581: 'If there are currently 15 swans, after 5 doublings, there will be 15 * 2 * 2 * 2 * 2 * 2 = 15 * 32 = [[480]] swans in the pond.' -> masked tokens ['48', '0']
- `chained` row 14587: 'However, he missed 2 days within the week, so he would spend 10 hours - 2 days x 2 hours/day = [[10]] hours - 4 hours = 6 hours on sports activities that week.' -> masked tokens ['10']
- `negative` row 120261: '-36 + 13 + -15 + -10 = [[-48]] degrees Fahrenheit' -> masked tokens ['48']
- `negative` row 120261: '-48 / 4 = [[-12]] degrees Fahrenheit' -> masked tokens ['12']
- `thousands` row 10937: 'The total area of the parking lot is 400 feet * 500 feet = [[200,000]] square feet.' -> masked tokens ['20', '0', ',', '00', '0']
- `thousands` row 32808: 'He gains 1,000 new followers every day for a year, which is 1,000 x 365 = [[365,000]] new followers.' -> masked tokens ['36', '5', ',', '00', '0']
- `thousands` row 32808: 'To find the total number of followers he will have, we subtract the number of people who unfollowed from the number of new followers he gained: 365,000 - 20,000 = [[345,000]].' -> masked tokens ['34', '5', ',', '00', '0']
- `fraction` row 29153: 'If 16 dozen cookies require 4 pounds of butter, then 1 dozen cookies require 4 pounds / 16 dozen = [[1/4]] pound of butter.' -> masked tokens ['1', '/', '4']
- `fraction` row 54675: 'If she sews the dresses for 4 hours each week, she can sew 4/12 = [[1/3]] of a dress each week.' -> masked tokens ['1', '/', '3']
- `fraction` row 69237: 'If 2/6 of the books have been sold, then 1/3 of the books have been sold because 2/6 divided by 2 = [[1/3]]' -> masked tokens ['1', '/', '3']

Arithmetic results left supervised because they sit in an excluded span (final answer, code fence, inline code, \boxed):

- 'For the easy round, Kim got 6 correct answers, and each correct answer is worth 2 points, so she earned 6 * 2 = 12 points in the easy round.'
- 'For the average round, Kim got 2 correct answers, and each correct answer is worth 3 points, so she earned 2 * 3 = 6 points in the average round.'
- 'We are given that the answer is 40, so we can write: 10 + 14 + 6 + 10 = 40.'
- 'However, Mr. Salazar noticed four rotten oranges, so the final answer is 36 - 4 = 32 oranges.'
- 'We are given that the answer is 41, which means that x = 41 - 11 = 30.'
- 'The second math problem had an answer twice as big as the answer of the first math problem, so the answer is 2 * 600 = 1200.'
- 'The third math problem had an answer 400 less than the combined total answers of the first and second math problems, so the answer is 1800 - 400 = 1400.'
- 'The second math problem has an answer twice as big as the first math problem, so the answer is 600 x 2 = 1200.'
- 'The third math problem has an answer 400 less than the combined total answers of the first and second math problems, so the answer is (600 + 1200) - 400 = 1400.'
- 'The second math problem had an answer twice as big as the first, so the answer is 600 * 2 = 1200.'

## smoltalk_full

- `decimal` row 42: 'The median is the middle value when the numbers are arranged in ascending order. Since there are eight numbers in the data set (an even number), the median will be the average of the two middle numbers. The two middle numbers are 5 and 8. The median is (5 + 8) / 2 = [[6.5]].' -> masked tokens ['6', '.', '5']
- `decimal` row 42: 'Q1 is the median of the lower half, which is (3 + 4) / 2 = [[3.5]].' -> masked tokens ['3', '.', '5']
- `decimal` row 7234: '1. Calculate the difference between the means of the two groups (8.2 cm - 7.1 cm = [[1.1]] cm)' -> masked tokens ['1', '.', '1']
- `money` row 59: '* After 1 year: $1,000 (principal) + $50 (interest) = [[$1,050]]' -> masked tokens ['1', ',', '05', '0']
- `money` row 59: '* After 2 years: $1,050 (new principal) + $52.50 (interest) = [[$1,102.50]]' -> masked tokens ['1', ',', '10', '2', '.', '50']
- `money` row 28776: "Home 1's revenue is $2,400 per month, which is $28,800 per year. The expenses are $1,000 per month, totaling $12,000 per year. The profit for Home 1 is $28,800 - $12,000 = [[$16,800]]." -> masked tokens ['16', ',', '80', '0']
- `percent` row 43115: 'For example, if a campaign generates $1000 in revenue and costs $500 to run, the ROI would be (1000 - 500) / 500 = [[100%]], indicating that the campaign generated a return equal to its cost.' -> masked tokens ['10', '0']
- `percent` row 50329: '0.4 * 100 = [[40%]]' -> masked tokens ['40']
- `percent` row 50329: '(230 / 350) * 100 = [[65.71%]]' -> masked tokens ['65', '.', '71']
- `chained` row 1: 'Median = (57.5 + 58.3) / 2 = [[57.9]]°F' -> masked tokens ['57', '.', '9']
- `chained` row 18: "Let's examine the equation x^2 + 1 = 0. This is a quadratic equation, and its discriminant is given by b^2 - 4ac, where a = 1, b = 0, and c = 1. The discriminant is then 0^2 - 4(1)(1) = [[-4]], which is negative." -> masked tokens ['4']
- `chained` row 19: "If we subtract the snail's final climb of 3 feet from the total depth, we're left with 20 - 3 = 17 feet that the snail needs to climb. However, in this scenario, it climbs at a rate of 2 feet per day. To find the number of days it takes to climb 17 feet at a rate of 2 feet per day, we divide the tot" -> masked tokens ['8', '.', '5']
- `latex` row 10: 'We proceed recursively. Suppose we can build $T_m$ towers using blocks of size $1, 2, \\ldots, m$. How many towers can we build using blocks of size $1, 2, \\ldots, m, m + 1$? If we remove the block of size $m + 1$ from such a tower (keeping all other blocks in order), we get a valid tower using block' -> masked tokens ['14', '58']
- `negative` row 86289: 'We can rewrite 7^7^7 as (-1)^7^7 modulo 8. Now, consider the inner exponent 7^7. This exponent is odd, because any odd power of an odd number remains odd. Therefore, (-1)^7^7 = [[-1]] modulo 8.' -> masked tokens ['1']
- `negative` row 143709: '78 - 512 = [[-434]]' -> masked tokens ['43', '4']
- `negative` row 265914: '3*26 = [[-2]]*(j - 2)' -> masked tokens ['2']
- `thousands` row 43269: 'The total capacity is 2100 + 1800 + 1900 + 1300 + 2000 + 1600 + 2300 = [[13,000]] units. ' -> masked tokens ['13', ',', '00', '0']
- `thousands` row 50356: 'Total males: 15,130 + 18,920 + 27,600 + 31,440 + 34,870 + 29,290 + 19,520 + 12,920 + 7,550 = [[197,240]]' -> masked tokens ['19', '7', ',', '24', '0']
- `thousands` row 50356: 'Total females: 13,440 + 16,890 + 23,920 + 28,430 + 30,780 + 25,130 + 16,330 + 10,400 + 6,100 = [[171,420]]' -> masked tokens ['17', '1', ',', '42', '0']
- `fraction` row 34: 'Then, the probability of at least one head is the complement of this probability, which is 1 - 1/32 = [[31/32]]. By focusing on the complement, we avoided having to calculate multiple cases and simplified the problem.' -> masked tokens ['31', '/', '32']

Arithmetic results left supervised because they sit in an excluded span (final answer, code fence, inline code, \boxed):

- "So, it will take the snail 18 days to climb to a point where it will reach the top on the next day's climb. However, since it actually reaches the top on the 19th day, it takes the snail 18 days plus "
- 'Multiplying these two results together, we find the final answer: 2,414 * 1.5 = 3,621.'
- 'Another possible interpretation is that the snail "reaches the top" when it climbs out of the well and stays out permanently. In this case, the answer is still 18 + 1 day for climbing out, but then it'
- 'Therefore, it will take the snail 18 days to climb 18 feet, and on the 19th day, it will reach the top of the 20-foot well. The answer is 18 + 1 = 19 days.'
- 'So, the correct answer is 18 days for the snail to be at 18 feet and then 1 more day to climb the final 2 feet. Therefore, it takes the snail 18 + 1 = 19 days to reach the top, but actually climb out '
- "So, the correct answer is that it will take the snail 10 - 0 = 10 days in this case, as it doesn't require an extra day to climb the final distance like in the previous scenario."
- 'So, it will take 18 days for the snail to climb the first 18 feet, and on the 19th day, it will climb out of the well. The answer is 18 + 1 = 19 days for the snail to reach the top of the well.'
- '3 + 4 = 7'
- 'Therefore, the snail will reach the top of the well on the 18th day of climbing, but since the question asks how many days it will take to reach the top, the answer is 18 days of climbing plus one mor'
- 'The factorial of a non-negative integer `n` is the product of all positive integers less than or equal to `n`. It is denoted by `n!`. For example, `5! = 5 * 4 * 3 * 2 * 1 = 120`.'

