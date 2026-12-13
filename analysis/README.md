# How often do AI safety grants grow?

On 12 December 2026 we downloaded all 3,119 public grants listed on [grantmaking.ai](https://app.grantmaking.ai) through its [API](https://app.grantmaking.ai/resources/api) and asked two questions. When a funder gives an organisation another grant, how big is it? And how often does an organisation receive a grant several times larger than any it has had before?

The grant data are © grantmaking.ai and its contributors, used under [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/). The files in this folder that hold that data are shared under the same licence.

## Files

- `scaling-grants.mjs`: the analysis. Run `node analysis/scaling-grants.mjs` (Node 18 or later), or paste it into the browser console on app.grantmaking.ai. It pulls the current data, so later runs will differ as grants are added.
- `results.json`: the numbers from our run on 12 December 2026.
- `scaling-grants.tsv`: the 28 grants that meet our definition of a scaling grant.

## Method

1. Of the 3,119 grants, 3,063 have a visible amount in US dollars and an award date.
2. We left out 210 grants to 79 universities and catch-all recipients (such as "Various Individuals and Organizations"). A university takes grants for many separate labs, so a bigger grant to it says nothing about one organisation growing. That leaves 2,853 grants to 945 recipients.
3. For each grant we found the grants the same recipient received on earlier dates. Grants on the same date do not count as earlier.
4. **Renewal size:** the grant divided by the same funder's previous grant to that recipient.
5. **Jump size:** the grant divided by the largest grant the recipient had received before, from any funder.
6. **Scaling grant:** at least $1 million and at least four times the largest earlier grant.
7. **New funder:** the funder had made no earlier grant to that recipient in the data.
8. We repeated the count for floors of $250,000, $500,000, $1 million, and $2 million, and for multiples of 2, 3, 4, 5, 8, and 10.

## Results

- **Renewals stay the same size.** Across 659 cases, the median new grant from the same funder was exactly the size of the previous one, and 45 percent were between half and double.
- **Big jumps are rare.** Of 1,313 grants to recipients with an earlier grant, 90 percent were at most double the largest earlier grant.
- **No natural cutoff.** Among grants of $1 million or more, the count falls off steadily as the jump grows: 55 below 1×, 28 at 1–2×, 26 at 2–4×, 17 at 4–8×, 6 at 8–16×, 5 at 16× or more.
- **28 scaling grants.** Coefficient Giving made 23. Up to 9 came from a new funder, 8 of them Coefficient Giving after the recipient's earlier grants from the Survival and Flourishing Fund (and, for MATS, the Long-Term Future Fund).

The pattern holds under every definition we tried:

| Floor | 2× | 3× | 4× | 5× | 8× | 10× |
|---|---|---|---|---|---|---|
| $250,000 | 83 | 60 | 41 | 33 | 16 | 14 |
| $500,000 | 69 | 52 | 36 | 28 | 14 | 12 |
| $1 million | 54 | 42 | **28** | 20 | 11 | 9 |
| $2 million | 36 | 30 | 22 | 14 | 8 | 7 |

Across all 24 versions, 20 to 38 percent came from a new funder, and Coefficient Giving made 69 to 100 percent.

## Limits

- Public grants only. Private grants and private amounts are not in the API, and most individual donors and lab contracts are not on grantmaking.ai.
- An organisation listed under two names, or funded through a fiscal sponsor, looks like two recipients. That can make a funder look new when it is not, so the new-funder count is an upper bound.
- Grants are compared as single amounts. A three-year grant after a one-year grant looks three times bigger than it is.
- 198 grants carry only a year, which the API dates to 1 January.
- Think tanks such as RAND and the Wilson Center stay in, although their grants may also fund separate projects.

## First grants by funder (added 13 December 2026)

For the first-grant preview we ran one more count on the same data, pulled again on 13 December 2026.

1. Same filters as above: a visible amount in US dollars, an award date, and no universities or catch-all recipients. That left 2,853 grants to 945 recipients.
2. A **first grant** is any grant made on the first date a recipient appears in the data. Recipients can be organisations, projects, or people.
3. We kept first grants dated 1 January 2023 or later: 1,245 grants. Their median size was $3,000, because many are small donations on Manifund. 13 percent were $150,000 or more.

| Funder | First grants since 2023 | Median | Middle half |
|---|---|---|---|
| Long-Term Future Fund | 179 | $36,000 | $12,800 to $60,000 |
| Survival and Flourishing Fund | 122 | $168,000 | $79,250 to $370,750 |
| Coefficient Giving | 113 | $250,087 | $100,000 to $775,000 |
| grantmaking.ai | 28 | $25,000 | $18,750 to $42,500 |
| AISTOF | 21 | $76,621 | $30,000 to $128,000 |

The table leaves out individual donors and regrantors. A recipient's first grant in this data may not be its first grant anywhere, since the data only holds grants that funders have made public.
