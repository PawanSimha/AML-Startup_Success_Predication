import pycountry, json

def alpha3_to_flag(code):
    try:
        c = pycountry.countries.get(alpha_3=code)
        if c and hasattr(c, 'alpha_2'):
            a2 = c.alpha_2
            return chr(ord(a2[0]) + 0x1F1E6 - ord('A')) + chr(ord(a2[1]) + 0x1F1E6 - ord('A'))
    except:
        pass
    return ""

countries = []
for c in sorted(pycountry.countries, key=lambda x: x.name):
    name = c.name.replace('"', "'")
    code = c.alpha_3
    flag = alpha3_to_flag(code)
    countries.append({"code": code, "name": name, "flag": flag})

lines = [
    'export interface Country { code: string; name: string; flag: string; }',
    '',
    'export const countries: Country[] = [',
]
for c in countries:
    lines.append(f'  {{ code: "{c["code"]}", name: "{c["name"]}", flag: "{c["flag"]}" }},')
lines.append('];')
lines.append('')

out_path = r"C:\Users\pawan\SNPSU\Projects\Under Progress Projects\Startup Success Prediction System\startup-iq\src\lib\countries.ts"
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"Written {len(countries)} countries to {out_path}")
