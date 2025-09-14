from typing import Dict, Any
import xml.etree.ElementTree as ET

class XSLTGenerator:
    def __init__(self):
        self.namespace = "http://www.w3.org/1999/XSL/Transform"
    
    def generate_xslt(self, mapping_schema: Dict[str, Any], edi_data: Dict[str, Any]) -> str:
        """Generate XSLT transformation from mapping schema"""
        
        transaction_type = edi_data.get('transaction_info', {}).get('transaction_type', '850')
        
        xslt_template = f'''<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
    <xsl:output method="xml" indent="yes" encoding="UTF-8"/>
    
    <!-- Main template -->
    <xsl:template match="/">
        <BusinessDocument>
            <xsl:attribute name="type">{transaction_type}</xsl:attribute>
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
{self._generate_segment_templates(mapping_schema)}
            <xsl:otherwise>
                <GenericSegment>
                    <xsl:attribute name="id"><xsl:value-of select="@id"/></xsl:attribute>
                    <xsl:copy-of select="*"/>
                </GenericSegment>
            </xsl:otherwise>
        </xsl:choose>
    </xsl:template>
    
{self._generate_utility_templates()}
    
</xsl:stylesheet>'''
        
        return xslt_template
    
    def _generate_segment_templates(self, mapping_schema: Dict[str, Any]) -> str:
        """Generate XSLT templates for each mapped segment"""
        
        templates = ""
        
        for rule in mapping_schema.get('mapping_rules', []):
            source_seg = rule.get('source_segment', '')
            target_elem = rule.get('target_element', '')
            transformation = rule.get('transformation', 'direct')
            
            if transformation == 'direct':
                templates += f'''
            <xsl:when test="@id='{source_seg}'">
                <{target_elem}>
                    <SegmentId>{source_seg}</SegmentId>
                    <xsl:copy-of select="*"/>
                </{target_elem}>
            </xsl:when>'''
            
            elif transformation == 'date_format':
                templates += f'''
            <xsl:when test="@id='{source_seg}'">
                <{target_elem}>
                    <SegmentId>{source_seg}</SegmentId>
                    <xsl:for-each select="*">
                        <xsl:choose>
                            <xsl:when test="string-length(.) = 6 and number(.) = number(.)">
                                <xsl:element name="{{local-name()}}">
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
                </{target_elem}>
            </xsl:when>'''
        
        return templates
    
    def _generate_utility_templates(self) -> str:
        """Generate utility templates for data transformation"""
        
        return '''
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
    </xsl:template>'''
    
    def generate_test_xslt(self) -> str:
        """Generate a simple test XSLT for validation"""
        
        return '''<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
    <xsl:output method="xml" indent="yes"/>
    
    <xsl:template match="/">
        <TestResult>
            <Status>Success</Status>
            <Message>XSLT transformation working correctly</Message>
            <Timestamp><xsl:value-of select="current-dateTime()"/></Timestamp>
        </TestResult>
    </xsl:template>
</xsl:stylesheet>'''