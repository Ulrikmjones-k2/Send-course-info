import msal
import requests
from dotenv import load_dotenv
import os
import logging
import traceback

load_dotenv()

CONFIG = {
    "tenantId": os.getenv("TENANT_ID"),
    "clientId": os.getenv("CLIENT_ID"),
    "clientSecret": os.getenv("CLIENT_SECRET"),
    "authority": f"https://login.microsoftonline.com/{os.getenv('TENANT_ID')}",
    "scopes": ["https://graph.microsoft.com/.default"],
}

def get_access_token():
    """
    Get access token using MSAL client credentials flow
    """
    try:
        app = msal.ConfidentialClientApplication(
            client_id=CONFIG["clientId"],
            client_credential=CONFIG["clientSecret"],
            authority=CONFIG["authority"]
        )

        result = app.acquire_token_for_client(scopes=CONFIG["scopes"])
        if result and "access_token" in result:
            print("✅ Access token acquired successfully")
            logging.info("✅ Access token acquired successfully")
            return result["access_token"]
        else:
            if result is None:
                print("❌ Failed to acquire access token: No result returned")
                logging.info("❌ Failed to acquire access token: No result returned")
            else:
                print(f"❌ Failed to acquire access token: {result.get('error_description', 'Unknown error')}")
                logging.info(f"❌ Failed to acquire access token: {result.get('error_description', 'Unknown error')}")
            return None
        
    except Exception as e:
        print(f"❌ Exception occurred while acquiring access token: {str(e)}")
        logging.info(f"❌ Exception occurred while acquiring access token: {str(e)}")
        return None

def send_email(data):
    """
    Send an email with the provided data
    """
    try:
        access_token = get_access_token()
        if not access_token:
            print("❌ No access token available, cannot send email")
            logging.info("❌ No access token available, cannot send email")
            return False
        # to_email = data['current_instructor']['email']
        to_email = os.getenv("SENDER_EMAIL")
        from_email = os.getenv("SENDER_EMAIL")

        subject = f"K2 Utdanning {data['title']}"
        body = f"""
            Hei {data['current_instructor']['name']}!<br>
            Her følger litt informasjon om kurset "{data['title']}". 😊<br><br>

            <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse; font-family: Arial, sans-serif; border: 1px solid #ddd;">
            <tr>
                <td style="font-weight: bold; padding: 8px; border: 1px solid #ddd; border-right: 2px solid #ddd;">Prosjekt nummer</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{data['coursedate_id']}</td>
            </tr>
            <tr>
                <td style="font-weight: bold; padding: 8px; border: 1px solid #ddd; border-right: 2px solid #ddd;">Kurs</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{data['title']}</td>
            </tr>
            <tr>
                <td style="font-weight: bold; padding: 8px; border: 1px solid #ddd; border-right: 2px solid #ddd;">Avdeling</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{data['avdeling']}</td>
            </tr>
            <tr>
                <td style="font-weight: bold; padding: 8px; border: 1px solid #ddd; border-right: 2px solid #ddd;">Start dato</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{data['start_at']}</td>
            </tr>
            <tr>
                <td style="font-weight: bold; padding: 8px; border: 1px solid #ddd; border-right: 2px solid #ddd;">Slutt dato</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{data['end_at']}</td>
            </tr>
            <tr>
                <td style="font-weight: bold; padding: 8px; border: 1px solid #ddd; border-right: 2px solid #ddd;">Dag</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{data['test_p_dato']}</td>
            </tr>
            <tr>
                <td style="font-weight: bold; padding: 8px; border: 1px solid #ddd; border-right: 2px solid #ddd;">Tidspunkt</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{data['time']}</td>
            </tr>
            <tr>
                <td style="font-weight: bold; padding: 8px; border: 1px solid #ddd; border-right: 2px solid #ddd;">Maks antall timer</td>
                <td style="padding: 8px; border: 1px solid #ddd;">{data['lesson_hours']}</td>
            </tr>
            </table>

            <br>Ta gjerne kontakt hvis du har spørsmål.<br><br>

            <div style="background-color: #000; padding: 15px; border-radius: 8px; display: inline-block;">
                <img src="https://k2utdanning.no/wp-content/uploads/sites/2/2024/05/cropped-K2utdanning_liggende_transp-2048x477.png"
                     alt="K2 Utdanning"
                     width="200"
                     style="display: block; border: 0; outline: none;">
            </div>


            <div id="Signature"><p style="text-align: left; text-indent: 0px; background-color: var(--darkColor_rgb_255__255__255_, rgb(255, 255, 255)); margin: 0cm 0px;"><span style="font-family: Aptos, sans-serif, serif, EmojiFont; font-size: 7pt; color: var(--darkColor_rgb_0__0__0_, rgb(0, 0, 0));">_____________________________________</span></p><p style="text-align: left; text-indent: 0px; background-color: var(--darkColor_rgb_255__255__255_, rgb(255, 255, 255)); margin: 0cm 0px;"><span style="font-family: Aptos, sans-serif, serif, EmojiFont; font-size: 10pt; color: var(--darkColor_rgb_0__0__0_, rgb(0, 0, 0));"><b>K2 Utdanning / K2 Kompetanse</b></span></p><p style="text-align: left; text-indent: 0px; background-color: var(--darkColor_rgb_255__255__255_, rgb(255, 255, 255)); margin: 0cm 0px;"><span style="font-family: Verdana, sans-serif, serif, EmojiFont; font-size: 10pt; color: var(--darkColor_black, black);"><b>IT Support</b></span></p><p style="text-align: left; text-indent: 0px; background-color: var(--darkColor_rgb_255__255__255_, rgb(255, 255, 255)); margin: 0cm 0px;"><span style="font-family: Verdana, sans-serif, serif, EmojiFont; font-size: 8pt; color: var(--darkColor_black, black);">+47 906 72 874</span></p><p style="text-align: left; text-indent: 0px; background-color: var(--darkColor_rgb_255__255__255_, rgb(255, 255, 255)); margin: 0cm 0px;"><span style="font-family: Arial, sans-serif, serif, EmojiFont; font-size: 8pt; color: var(--darkColor_black, black);">––––––––––––––––––––––––––––</span></p><p style="text-align: left; text-indent: 0px; background-color: var(--darkColor_rgb_255__255__255_, rgb(255, 255, 255)); margin: 0cm 0px;"><span style="font-family: Verdana, sans-serif, serif, EmojiFont; font-size: 10pt; color: var(--darkColor_black, black);"><b>K2 kompetanse</b></span></p><p style="text-align: left; text-indent: 0px; background-color: var(--darkColor_rgb_255__255__255_, rgb(255, 255, 255)); margin: 0cm 0px;"><span style="font-family: Verdana, sans-serif, serif, EmojiFont; font-size: 8pt; color: var(--darkColor_black, black);">FRIENDS AT WORK, Storgaten 30-32, 3126 Tønsberg</span></p><p style="text-align: left; text-indent: 0px; background-color: var(--darkColor_rgb_255__255__255_, rgb(255, 255, 255)); margin: 0cm 0px;"><span style="font-family: Verdana, sans-serif, serif, EmojiFont; font-size: 8pt; color: var(--darkColor_black, black);">k2utdanning.no</span></p></div>
        """

        email_data = {
            "message": {
                "subject": subject,
                "body": {
                    "contentType": "HTML",
                    "content": body
                },
                "toRecipients": [
                    {
                        "emailAddress": {
                            "address": to_email
                        }
                    }
                ]
            },
            "saveToSentItems": "true"
        }

        endpoint = f"https://graph.microsoft.com/v1.0/users/{from_email}/sendMail"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

        response = requests.post(endpoint, headers=headers, json=email_data)
        if response.status_code == 202:
            print("✅ Email sent successfully")
            logging.info("✅ Email sent successfully")
            return True
        else:
            print(f"❌ Failed to send email: {response.status_code} {response.text}")
            logging.info(f"❌ Failed to send email: {response.status_code} {response.text}")
            return False

    except Exception as e:
        print(f"❌ Exception occurred while sending email: {str(e)}")
        logging.info(f"❌ Exception occurred while sending email: {str(e)}")
        traceback.print_exc()
        return False
    finally:
        print("📧 send_email function execution completed")
        logging.info("📧 send_email function execution completed")
        return True
