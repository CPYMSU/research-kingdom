# Parallel lines

Several lines widen a search. They also produce more accidental findings and more ways to damage files. This page covers the division of work, the brief, the safety of files and the final comparison.

## Divide the territory

| Divide by | Works when | Watch for |
|---|---|---|
| Body of data | The question is open and the data are rich. One line takes trade and another takes energy. | One world event can appear in every line. It is still one finding. |
| Way of looking | One phenomenon has several sides, such as who leaves, who returns and what happens to prices. | Lines that read the same table share its defects. |
| Stage | A map of the literature comes first and tells the other lines what is known. | The other lines wait for it. |

Give each line its own territory. Two lines on the same question and data cost twice as much and are not independent. Two to four lines are usually enough, because one person must still understand every result.

## Give each person or session one role

- **Integrator.** Writes RULES.md, answers questions, runs each survivor's main script again, compares the lines and writes SUMMARY.md. One person or session holds this role from start to finish.
- **Line explorer.** Works in one folder, writes the cards, computes, and reports survivors and failures alike.
- **Literature reader.** Maps what is known with verified identifiers, and says which sources could not be opened.
- **Verifier.** Tries to break one line's survivors after that line has finished. See [verification](verification.md).

One person can run all lines in turn. The rules and the record stay the same.

## Decide whether agents are worth their cost

Each agent starts without your context, reads the same background again and returns a summary that loses detail. Agents help when the lines are independent and each one needs a long stretch of reading or computing. For a design question or a few computations, do the work yourself.

Start agents only when the user has asked for them or agreed to them. Say how many, what each one does and roughly what the work will use. An agent's report is evidence to check. It carries no permission from the user.

## Write the brief

A line knows only what its brief says. [Two briefs](../assets/briefs.md) can be copied. These parts are the ones most often forgotten:

- the author's bar in the author's own words;
- what earlier work already covers, so that the line does not find it again;
- the known defects of the data;
- the reserved data, named exactly;
- permission to keep nothing;
- limits on time, memory and downloads.

Mark suggested directions as suggestions. An explorer who receives a hypothesis tends to confirm it.

## Keep files and data safe

- Give each folder one writer. Read shared tables and never change them.
- Write large intermediate files to a local folder that is not synchronised, and record the path.
- Name each input file in full and record its hash. A script that opens the first file in a folder reads a different one after the next download.
- Remove the reserved rows before printing anything, including headers, samples and totals. If someone sees a reserved value by accident, write down which value and when, because the later plan must disclose it.
- Read access keys at run time from outside the project. Never print or store them.
- Save each web source with its address, the date and the passage used. Freeze a list built from sources before looking at any outcome.
- Respect sites that refuse automatic access, and record what is missing.
- Some programs stop an agent from writing report files. The agent then returns the full text, and the integrator saves it and says so in the file.
- Before writing to a shared record, check whether another person or program has changed it.

## Bring the lines together

1. Run `explore.py check` and `explore.py tally` on the whole folder.
2. Run the main script of each survivor again from the original data and compare every reported number.
3. Ask whether two lines found the same thing, or the same defect.
4. When one line finds a defect in shared data, check the survivors of every other line for it.
5. Rank all survivors by one standard. A line has no right to a place on the list.
6. Record the defects where later users of the data will see them.
