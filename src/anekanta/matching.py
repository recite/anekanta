"""Author/year matching for the baseline extractor."""

import re


def author_year_pattern(author, year, coauthor=None):
    """Match one surname or an explicit pair of surnames in publication order."""
    if coauthor is None:
        names = rf"{re.escape(author)}(?:\s+et al\.)?"
    else:
        # PDF text can retain a line-ending hyphen in either surname.
        first, second = (
            r"(?:-\s+)?".join(map(re.escape, name)) for name in (author, coauthor)
        )
        names = rf"{first}\s+(?:and|&)\s+{second}"
    return (
        rf"(?<!\w){names}(?:['\u2019]s)?"
        rf"(?:,\s*|\s*\(\s*|\s+){re.escape(year)}[a-z]?(?!\w)"
    )


def split_sentences(text):
    """Split text at likely sentence boundaries.

    Reference:
    http://stackoverflow.com/questions/8465335/a-regex-for-extracting-
           sentence-from-a-paragraph-in-python
    """
    sentence_enders = re.compile(
        r"""
        # Split sentences on whitespace between them.
        (?:               # Group for two positive lookbehinds.
          (?<=[.!?])      # Either an end of sentence punct,
        | (?<=[.!?]['"])  # or end of sentence punct and quote.
        )                 # End group of two positive lookbehinds.
        (?<!  \bMr\.   )    # Don't end sentence on "Mr."
        (?<!  \bMrs\.  )    # Don't end sentence on "Mrs."
        (?<!  \bJr\.   )    # Don't end sentence on "Jr."
        (?<!  \bDr\.   )    # Don't end sentence on "Dr."
        (?<!  \bProf\. )    # Don't end sentence on "Prof."
        (?<!  \bSr\.   )    # Don't end sentence on "Sr."
        (?<!  \bSen\.  )
        (?<!  \bMs\.   )
        (?<!  \bRep\.  )
        (?<!  \bGov\.  )
        (?<!  \bet\ al\.  )
        (?<!  \bSt\.   )
        (?<!  \be\.g\.  )
        (?<!  \bi\.e\.  )
        (?<!  \bU\.S\.  )
        (?<!  \bp\.  )      # Don't end sentence on "p." (page)
        \s+               # Split on whitespace between sentences.
        """,
        re.IGNORECASE | re.VERBOSE,
    )
    return sentence_enders.split(text)
