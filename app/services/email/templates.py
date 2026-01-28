from jinja2 import Template
from typing import Dict, Any
from ...config import settings


class EmailTemplateService:
    def __init__(self):
        self.templates = {
            "tr": self._get_turkish_template(),
            "en": self._get_english_template()
        }
    
    def render_email(self, language: str, context: Dict[str, Any]) -> Dict[str, str]:
        """Render email template with given context"""
        template = self.templates.get(language, self.templates["tr"])
        
        subject = template["subject_template"].render(**context)
        html_content = template["html_template"].render(**context)
        text_content = template["text_template"].render(**context)
        
        return {
            "subject": subject,
            "html_content": html_content,
            "text_content": text_content
        }
    
    def _get_turkish_template(self) -> Dict[str, Template]:
        context = {
            "business_name": "İşletme Adı",
            "city": "Şehir",
            "category": "Kategori",
            "unsubscribe_link": f"{settings.base_url}/unsubscribe?token=UNSUBSCRIBE_TOKEN",
            "cta_link": f"{settings.base_url}/contact"
        }
        
        subject_template = Template(f"{{{{ business_name }}}} için Ignisfer'de ücretsiz görünürlük")
        
        html_template = Template(f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Ignisfer İşbirliği</title>
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2 style="color: #2c5f2d;">Merhaba {{{{ business_name }}}} ekibi,</h2>
        
        <p>{{{{ city }}}}'de {{{{ category }}}} alanında hizmet verdiğinizi gördüm. Ignisfer, kamp/karavan severlerin lokasyon ve rota keşfettiği sosyal platform.</p>
        
        <p>İşletmenizi Ignisfer'de ücretsiz listeleyip (konum, fotoğraf, imkanlar, iletişim) doğaseverlere daha hızlı ulaştırabiliriz.</p>
        
        <p><strong>Avantajlar:</strong></p>
        <ul>
            <li>Ücretsiz profil oluşturma</li>
            <li>Daha fazla görünürlük</li>
            <li>Doğrudan rezervasyon talepleri</li>
            <li>Topluluk puanlaması</li>
        </ul>
        
        <p style="margin: 30px 0;">
            <a href="{{{{ cta_link }}}}" style="background-color: #2c5f2d; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                Detaylı Bilgi Alın
            </a>
        </p>
        
        <hr style="border: 1px solid #eee; margin: 30px 0;">
        
        <p style="font-size: 12px; color: #666;">
            Bu e-posta Ignisfer platformundan gönderilmiştir. Eğer daha fazla e-posta almak istemiyorsanız, 
            <a href="{{{{ unsubscribe_link }}}}" style="color: #2c5f2d;">buraya tıklayarak abonelikten çıkabilirsiniz.</a>
        </p>
        
        <p style="font-size: 12px; color: #666;">
            Ignisfer - Doğa Severlerin Sosyal Platformu<br>
            <a href="https://ignisfer.com" style="color: #2c5f2d;">www.ignisfer.com</a>
        </p>
    </div>
</body>
</html>
        """)
        
        text_template = Template(f"""
Merhaba {{{{ business_name }}}} ekibi,

{{{{ city }}}}'de {{{{ category }}}} alanında hizmet verdiğinizi gördüm. Ignisfer, kamp/karavan severlerin lokasyon ve rota keşfettiği sosyal platform.

İşletmenizi Ignisfer'de ücretsiz listeleyip (konum, fotoğraf, imkanlar, iletişim) doğaseverlere daha hızlı ulaştırabiliriz.

Avantajlar:
- Ücretsiz profil oluşturma
- Daha fazla görünürlük
- Doğrudan rezervasyon talepleri
- Topluluk puanlaması

Detaylı bilgi için: {{{{ cta_link }}}}

---
Bu e-posta Ignisfer platformundan gönderilmiştir. Eğer daha fazla e-posta almak istemiyorsanız, 
{{{{ unsubscribe_link }}}} adresinden abonelikten çıkabilirsiniz.

Ignisfer - Doğa Severlerin Sosyal Platformu
www.ignisfer.com
        """)
        
        return {
            "subject_template": subject_template,
            "html_template": html_template,
            "text_template": text_template
        }
    
    def _get_english_template(self) -> Dict[str, Template]:
        subject_template = Template("Free visibility on Ignisfer for {{ business_name }}")
        
        html_template = Template(f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Ignisfer Partnership</title>
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2 style="color: #2c5f2d;">Hello {{{{ business_name }}}} team,</h2>
        
        <p>We noticed you're in the {{{{ category }}}} business in {{{{ city }}}}. Ignisfer is a social platform where camping and caravan lovers discover locations and routes.</p>
        
        <p>We can help you list your business for free on Ignisfer (location, photos, facilities, contact) and reach nature enthusiasts faster.</p>
        
        <p><strong>Benefits:</strong></p>
        <ul>
            <li>Free profile creation</li>
            <li>Increased visibility</li>
            <li>Direct booking requests</li>
            <li>Community ratings</li>
        </ul>
        
        <p style="margin: 30px 0;">
            <a href="{{{{ cta_link }}}}" style="background-color: #2c5f2d; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block;">
                Get More Information
            </a>
        </p>
        
        <hr style="border: 1px solid #eee; margin: 30px 0;">
        
        <p style="font-size: 12px; color: #666;">
            This email was sent from the Ignisfer platform. If you no longer wish to receive emails, 
            <a href="{{{{ unsubscribe_link }}}}" style="color: #2c5f2d;">click here to unsubscribe.</a>
        </p>
        
        <p style="font-size: 12px; color: #666;">
            Ignisfer - Social Platform for Nature Lovers<br>
            <a href="https://ignisfer.com" style="color: #2c5f2d;">www.ignisfer.com</a>
        </p>
    </div>
</body>
</html>
        """)
        
        text_template = Template(f"""
Hello {{{{ business_name }}}} team,

We noticed you're in the {{{{ category }}}} business in {{{{ city }}}}. Ignisfer is a social platform where camping and caravan lovers discover locations and routes.

We can help you list your business for free on Ignisfer (location, photos, facilities, contact) and reach nature enthusiasts faster.

Benefits:
- Free profile creation
- Increased visibility
- Direct booking requests
- Community ratings

Get more information: {{{{ cta_link }}}}

---
This email was sent from the Ignisfer platform. If you no longer wish to receive emails, 
unsubscribe here: {{{{ unsubscribe_link }}}}

Ignisfer - Social Platform for Nature Lovers
www.ignisfer.com
        """)
        
        return {
            "subject_template": subject_template,
            "html_template": html_template,
            "text_template": text_template
        }