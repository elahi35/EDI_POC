<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
    <xsl:output method="xml" indent="yes" encoding="UTF-8"/>
    
    <!-- Main template -->
    <xsl:template match="/">
        <BusinessDocument>
            <xsl:attribute name="type">850</xsl:attribute>
            <xsl:attribute name="generated">
                <xsl:value-of select="current-dateTime()"/>
            </xsl:attribute>
            
            <Header>
                <xsl:apply-templates select="//TransactionInfo"/>
            </Header>
            
            <Body>
                <xsl:apply-templates select="//Segments/Segment"/>
            </Body>
        </BusinessDocument>
    </xsl:template>
    
    <!-- Transaction Info template -->
    <xsl:template match="TransactionInfo">
        <TransactionDetails>
            <Type><xsl:value-of select="TransactionType"/></Type>
            <ControlNumber><xsl:value-of select="ControlNumber"/></ControlNumber>
            <Sender><xsl:value-of select="Sender"/></Sender>
            <Receiver><xsl:value-of select="Receiver"/></Receiver>
            <Date><xsl:value-of select="Date"/></Date>
        </TransactionDetails>
    </xsl:template>
    
    <!-- Segment templates -->
    <xsl:template match="Segment">
        <xsl:choose>

            <xsl:when test="@id='ST'">
                <TransactionHeader>
                    <SegmentId>ST</SegmentId>
                    <xsl:copy-of select="*"/>
                </TransactionHeader>
            </xsl:when>
            <xsl:when test="@id='BEG'">
                <BeginningSegment>
                    <SegmentId>BEG</SegmentId>
                    <xsl:copy-of select="*"/>
                </BeginningSegment>
            </xsl:when>
            <xsl:when test="@id='DTM'">
                <DateTime>
                    <SegmentId>DTM</SegmentId>
                    <xsl:for-each select="*">
                        <xsl:choose>
                            <xsl:when test="string-length(.) = 6 and number(.) = number(.)">
                                <xsl:element name="{local-name()}">
                                    <xsl:call-template name="format-date">
                                        <xsl:with-param name="date" select="."/>
                                    </xsl:call-template>
                                </xsl:element>
                            </xsl:when>
                            <xsl:otherwise>
                                <xsl:copy-of select="."/>
                            </xsl:otherwise>
                        </xsl:choose>
                    </xsl:for-each>
                </DateTime>
            </xsl:when>
            <xsl:when test="@id='N1'">
                <PartyIdentification>
                    <SegmentId>N1</SegmentId>
                    <xsl:copy-of select="*"/>
                </PartyIdentification>
            </xsl:when>
            <xsl:when test="@id='PO1'">
                <BaselineItemData>
                    <SegmentId>PO1</SegmentId>
                    <xsl:copy-of select="*"/>
                </BaselineItemData>
            </xsl:when>
            <xsl:otherwise>
                <GenericSegment>
                    <xsl:attribute name="id"><xsl:value-of select="@id"/></xsl:attribute>
                    <xsl:copy-of select="*"/>
                </GenericSegment>
            </xsl:otherwise>
        </xsl:choose>
    </xsl:template>
    

    <!-- Utility template for date formatting -->
    <xsl:template name="format-date">
        <xsl:param name="date"/>
        <xsl:if test="string-length($date) = 6">
            <xsl:variable name="year">
                <xsl:choose>
                    <xsl:when test="substring($date, 1, 2) &lt; 50">
                        <xsl:value-of select="concat('20', substring($date, 1, 2))"/>
                    </xsl:when>
                    <xsl:otherwise>
                        <xsl:value-of select="concat('19', substring($date, 1, 2))"/>
                    </xsl:otherwise>
                </xsl:choose>
            </xsl:variable>
            <xsl:variable name="month" select="substring($date, 3, 2)"/>
            <xsl:variable name="day" select="substring($date, 5, 2)"/>
            <xsl:value-of select="concat($year, '-', $month, '-', $day)"/>
        </xsl:if>
    </xsl:template>
    
    <!-- Utility template for currency formatting -->
    <xsl:template name="format-currency">
        <xsl:param name="amount"/>
        <xsl:value-of select="format-number($amount, '#,##0.00')"/>
    </xsl:template>
    
</xsl:stylesheet>