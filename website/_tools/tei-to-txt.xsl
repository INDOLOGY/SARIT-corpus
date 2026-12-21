<?xml version="1.0" encoding="UTF-8"?>
<!--
  TEI → plain text, for the "TXT" downloads of the SARIT corpus site.

  Run by website/_tools/make_txt.py during the GitHub Actions build; the .txt files are
  written to website/data/txt/ and are not committed to the repository.

  What the plain text contains
    * no teiHeader: make_txt.py puts a short preamble (title, author, source edition,
      licence, address of the TEI file) above the text, from the site's catalogue;
    * the text of <front>, <body> and <back>: headings, paragraphs and verses, one verse
      line per line, a blank line between paragraphs, verses and divisions;
    * the editor's reading where the TEI offers a choice: <lem> rather than <rdg>,
      <corr>/<reg>/<expan> rather than <sic>/<orig>/<abbr>; deleted text is left out;
    * notes in square brackets at the place where they stand, if $notes = 'yes' (default);
    * page breaks as [p. N] if $pages = 'yes' (default 'no').

  Whitespace is tidied afterwards by make_txt.py (runs of spaces, spaces at line ends,
  more than one blank line).
-->
<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:tei="http://www.tei-c.org/ns/1.0"
    exclude-result-prefixes="tei">

  <xsl:output method="text" encoding="UTF-8"/>

  <xsl:param name="notes" select="'yes'"/>
  <xsl:param name="pages" select="'no'"/>

  <xsl:variable name="NL" select="'&#10;'"/>
  <xsl:variable name="PARA" select="'&#10;&#10;'"/>

  <!-- ===================== the text ===================== -->
  <xsl:template match="/">
    <xsl:apply-templates select="(//tei:text)[1]"/>
    <xsl:value-of select="$NL"/>
  </xsl:template>

  <!-- ===================== things left out ===================== -->
  <xsl:template match="tei:teiHeader | tei:facsimile | tei:fw | tei:del | tei:rdg | tei:rdgGrp
                       | tei:witDetail | tei:sic[parent::tei:choice] | tei:orig[parent::tei:choice]
                       | tei:abbr[parent::tei:choice] | tei:figDesc | tei:interpGrp | tei:spanGrp
                       | tei:linkGrp | tei:certainty | tei:respons | tei:index | tei:graphic
                       | tei:ptr | tei:anchor | tei:milestone | tei:cb"/>

  <!-- comments and processing instructions -->
  <xsl:template match="comment() | processing-instruction()"/>

  <!-- an apparatus entry without a lemma: keep the first reading as the text -->
  <xsl:template match="tei:app[not(tei:lem)]">
    <xsl:apply-templates select="(tei:rdg | tei:rdgGrp/tei:rdg)[1]/node()"/>
  </xsl:template>

  <!-- a choice without a preferred member: keep the first child -->
  <xsl:template match="tei:choice[not(tei:corr | tei:reg | tei:expan)]">
    <xsl:apply-templates select="*[1]"/>
  </xsl:template>

  <!-- ===================== text ===================== -->
  <!-- whitespace in the source (indentation, line ends) becomes a plain space -->
  <xsl:template match="text()">
    <xsl:value-of select="translate(., '&#9;&#10;&#13;', '   ')"/>
  </xsl:template>

  <!-- block-level elements: a blank line before and after -->
  <xsl:template match="tei:div | tei:div1 | tei:div2 | tei:div3 | tei:div4 | tei:div5 | tei:div6 | tei:div7
                       | tei:p | tei:ab | tei:lg | tei:head | tei:trailer | tei:byline | tei:dateline
                       | tei:closer | tei:opener | tei:salute | tei:signed | tei:docTitle | tei:titlePage
                       | tei:docAuthor | tei:docImprint | tei:docEdition | tei:argument | tei:epigraph
                       | tei:list | tei:table | tei:sp | tei:castList | tei:front | tei:body | tei:back
                       | tei:listBibl | tei:quote[tei:lg or tei:p or tei:l]">
    <xsl:value-of select="$PARA"/>
    <xsl:apply-templates/>
    <xsl:value-of select="$PARA"/>
  </xsl:template>

  <!-- one verse line, or one list item / table row / speaker, per line -->
  <xsl:template match="tei:l | tei:item | tei:row | tei:speaker | tei:titlePart">
    <xsl:value-of select="$NL"/>
    <xsl:apply-templates/>
  </xsl:template>

  <xsl:template match="tei:cell">
    <xsl:if test="preceding-sibling::tei:cell"><xsl:text>&#9;</xsl:text></xsl:if>
    <xsl:apply-templates/>
  </xsl:template>

  <!-- line breaks: inside a word (break="no") nothing, otherwise a space -->
  <xsl:template match="tei:lb">
    <xsl:if test="not(@break = 'no')"><xsl:text> </xsl:text></xsl:if>
  </xsl:template>

  <xsl:template match="tei:caesura"><xsl:text> </xsl:text></xsl:template>

  <xsl:template match="tei:pb">
    <xsl:choose>
      <xsl:when test="$pages = 'yes' and @n">
        <xsl:text> [p. </xsl:text>
        <xsl:if test="@ed"><xsl:value-of select="@ed"/><xsl:text> </xsl:text></xsl:if>
        <xsl:value-of select="@n"/>
        <xsl:text>] </xsl:text>
      </xsl:when>
      <xsl:when test="not(@break = 'no')"><xsl:text> </xsl:text></xsl:when>
    </xsl:choose>
  </xsl:template>

  <xsl:template match="tei:gap">
    <xsl:text>[…]</xsl:text>
  </xsl:template>

  <!-- notes: in square brackets where they stand, or left out -->
  <xsl:template match="tei:note">
    <xsl:if test="$notes = 'yes' and normalize-space(.)">
      <xsl:text> [</xsl:text>
      <xsl:apply-templates/>
      <xsl:text>] </xsl:text>
    </xsl:if>
  </xsl:template>

  <!-- a block inside a note must not break the note's lines -->
  <xsl:template match="tei:note//tei:p | tei:note//tei:lg | tei:note//tei:l | tei:note//tei:ab">
    <xsl:text> </xsl:text>
    <xsl:apply-templates/>
    <xsl:text> </xsl:text>
  </xsl:template>

  <!-- labels (verse numbers and the like) are kept, set off by spaces -->
  <xsl:template match="tei:label">
    <xsl:text> </xsl:text>
    <xsl:apply-templates/>
    <xsl:text> </xsl:text>
  </xsl:template>

  <!-- everything else: just its content -->
  <xsl:template match="*">
    <xsl:apply-templates/>
  </xsl:template>

</xsl:stylesheet>
