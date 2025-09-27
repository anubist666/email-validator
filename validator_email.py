import re
import smtplib
import dns.resolver
import json

def validate_email_smtp(email):
    result = {
        "email": email,
        "valid_format": False,
        "mx_records": [],
        "steps": [],
        "final_status": "invalid",
        "smtp_code": None
    }

    # Проверка формата email
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(email_regex, email):
        return result
    result["valid_format"] = True

    domain = email.split("@")[-1]

    try:
        # Получаем MX записи
        mx_records = dns.resolver.resolve(domain, "MX")
        mx_hosts = [str(r.exchange).rstrip('.') for r in mx_records]
        result["mx_records"] = mx_hosts
    except Exception as e:
        result["steps"].append({"dns_lookup": {"error": str(e)}})
        return result

    # Берём первый MX сервер
    for mx in mx_hosts:
        try:
            server = smtplib.SMTP(mx, 25, timeout=10)
            code, msg = server.connect(mx)
            result["steps"].append({"connect": {"mx": mx, "code": code, "msg": msg.decode() if isinstance(msg, bytes) else msg}})
            
            code, msg = server.helo()
            result["steps"].append({"helo": {"code": code, "msg": msg.decode() if isinstance(msg, bytes) else msg}})
            
            code, msg = server.mail("validator@example.com")
            result["steps"].append({"mail_from": {"code": code, "msg": msg.decode() if isinstance(msg, bytes) else msg}})
            
            code, msg = server.rcpt(email)
            result["steps"].append({"rcpt_to": {"email": email, "code": code, "msg": msg.decode() if isinstance(msg, bytes) else msg}})
            result["smtp_code"] = code

            code_quit, msg_quit = server.quit()
            result["steps"].append({"quit": {"code": code_quit, "msg": msg_quit.decode() if isinstance(msg_quit, bytes) else msg_quit}})
            
            # Проверка ответа
            if code == 250:
                result["final_status"] = "valid"
            else:
                result["final_status"] = "invalid"

            return result

        except Exception as e:
            result["steps"].append({"smtp_error": {"mx": mx, "error": str(e)}})
            continue

    return result


def main():
    while True:
        print("\nEmail Validator\n")
        print("Email Validator [ создатель - @osintapolov ] {email validator}\n")

        email = input("> Отправьте email address: ").strip()
        result = validate_email_smtp(email)
        print("\nРезультаты SMTP запроса:")
        print(json.dumps(result, indent=2, ensure_ascii=False))

        input("\n> Нажмите Enter чтобы вернуться назад…")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nВыход...")
