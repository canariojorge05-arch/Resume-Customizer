import JSZip from 'jszip';
import { DOMParser } from 'xmldom';

export interface DocxExtractionResult {
  success: boolean;
  html?: string;
  text?: string;
  error?: string;
}

export class DocxFallbackService {
  /**
   * Extract text content from DOCX file using JSZip
   * This is a fallback method when LibreOffice service is not available
   */
  async extractDocxContent(docxBuffer: Buffer): Promise<DocxExtractionResult> {
    try {
      // Load DOCX file as ZIP
      const zip = await JSZip.loadAsync(docxBuffer);
      
      // Get the main document content
      const documentXml = await zip.file('word/document.xml')?.async('text');
      if (!documentXml) {
        throw new Error('Could not find document.xml in DOCX file');
      }

      // Parse XML content
      const parser = new DOMParser();
      const doc = parser.parseFromString(documentXml, 'text/xml');
      
      // Extract text from paragraphs and runs
      const textContent = this.extractTextFromXml(doc);
      
      // Convert to basic HTML format
      const htmlContent = this.convertTextToHtml(textContent);
      
      return {
        success: true,
        html: htmlContent,
        text: textContent
      };
      
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error during DOCX extraction'
      };
    }
  }

  private extractTextFromXml(doc: Document): string {
    const textParts: string[] = [];
    
    // Find all text nodes in the document
    const textNodes = this.getElementsByTagName(doc, 'w:t');
    
    for (const textNode of textNodes) {
      const text = textNode.textContent;
      if (text && text.trim()) {
        textParts.push(text);
      }
    }
    
    return textParts.join(' ').trim();
  }

  private getElementsByTagName(doc: Document, tagName: string): Element[];
  private getElementsByTagName(element: Element, tagName: string): Element[];
  private getElementsByTagName(docOrElement: Document | Element, tagName: string): Element[] {
    const elements: Element[] = [];
    const nodeList = docOrElement.getElementsByTagName(tagName);
    
    for (let i = 0; i < nodeList.length; i++) {
      const node = nodeList.item(i);
      if (node && node.nodeType === 1) { // Element node
        elements.push(node as Element);
      }
    }
    
    return elements;
  }

  private convertTextToHtml(text: string): string {
    // Split text into paragraphs (basic heuristic)
    const paragraphs = text.split(/\n\s*\n/).filter(p => p.trim());
    
    if (paragraphs.length === 0) {
      paragraphs.push(text);
    }

    // Create basic HTML structure
    const htmlParagraphs = paragraphs.map(p => {
      const trimmed = p.trim().replace(/\s+/g, ' ');
      return `<p style="margin-bottom: 12px; line-height: 1.4;">${this.escapeHtml(trimmed)}</p>`;
    });

    return `
<div style="font-family: Calibri, sans-serif; font-size: 11pt; line-height: 1.15; margin: 0; padding: 40px; max-width: 8.5in; background: white;">
  ${htmlParagraphs.join('\n  ')}
</div>`.trim();
  }

  private escapeHtml(text: string): string {
    const div = { innerHTML: '' } as any;
    div.textContent = text;
    return div.innerHTML || text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  /**
   * Enhanced extraction that attempts to preserve some structure
   */
  async extractDocxContentEnhanced(docxBuffer: Buffer): Promise<DocxExtractionResult> {
    try {
      const zip = await JSZip.loadAsync(docxBuffer);
      const documentXml = await zip.file('word/document.xml')?.async('text');
      
      if (!documentXml) {
        throw new Error('Could not find document.xml in DOCX file');
      }

      const parser = new DOMParser();
      const doc = parser.parseFromString(documentXml, 'text/xml');
      
      // Extract structured content
      const htmlContent = this.extractStructuredHtml(doc);
      const textContent = this.extractPlainText(htmlContent);
      
      return {
        success: true,
        html: htmlContent,
        text: textContent
      };
      
    } catch (error) {
      // Fallback to simple extraction
      return this.extractDocxContent(docxBuffer);
    }
  }

  private extractStructuredHtml(doc: Document): string {
    const htmlParts: string[] = [];
    
    // Find all paragraphs
    const paragraphs = this.getElementsByTagName(doc, 'w:p');
    
    for (const paragraph of paragraphs) {
      const paragraphText = this.extractParagraphText(paragraph);
      if (paragraphText.trim()) {
        // Check if it's a heading (basic heuristic)
        const isHeading = this.isHeadingParagraph(paragraph);
        
        if (isHeading) {
          htmlParts.push(`<h3 style="font-size: 14pt; font-weight: bold; color: #0066cc; margin: 16px 0 8px 0;">${this.escapeHtml(paragraphText)}</h3>`);
        } else {
          htmlParts.push(`<p style="margin-bottom: 8px; line-height: 1.3;">${this.escapeHtml(paragraphText)}</p>`);
        }
      }
    }

    return `
<div style="font-family: Calibri, sans-serif; font-size: 11pt; line-height: 1.15; margin: 0; padding: 40px; max-width: 8.5in; background: white;">
  ${htmlParts.join('\n  ')}
</div>`.trim();
  }

  private extractParagraphText(paragraph: Element): string {
    const textParts: string[] = [];
    const runs = this.getElementsByTagName(paragraph, 'w:r');
    
    for (const run of runs) {
      const textNodes = this.getElementsByTagName(run, 'w:t');
      for (const textNode of textNodes) {
        const text = textNode.textContent;
        if (text) {
          textParts.push(text);
        }
      }
    }
    
    return textParts.join('').trim();
  }

  private isHeadingParagraph(paragraph: Element): boolean {
    // Simple heuristic: check for style or formatting that might indicate a heading
    const paragraphProps = paragraph.getElementsByTagName('w:pPr')[0];
    if (paragraphProps) {
      const style = paragraphProps.getElementsByTagName('w:pStyle')[0];
      if (style) {
        const val = style.getAttribute('w:val');
        return val ? val.toLowerCase().includes('heading') : false;
      }
    }
    
    // Fallback: check if text is short and might be a title
    const text = this.extractParagraphText(paragraph);
    return text.length < 100 && text.length > 0 && !text.includes('.');
  }

  private extractPlainText(html: string): string {
    return html
      .replace(/<[^>]*>/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  }
}

export const docxFallbackService = new DocxFallbackService();
