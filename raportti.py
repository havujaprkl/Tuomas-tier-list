from datetime import datetime
import os
import requests
import yfinance as yf

# Kaikki 25 yhtiötä kuvan listalta Yahoo Finance -tunnuksineen
OSAKKEET = {
    "Puolijohteet": {
        "TSMC": "TSM",
        "AMD": "AMD",
        "Broadcom": "AVGO",
        "Nvidia": "NVDA",
        "Marvell": "MRVL",
    },
    "Muisti": {
        "SK Hynix": "000660.KS",
        "Micron": "MU",
    },
    "Optiikka ja tietoverkot": {
        "Coherent": "COHR",
        "Arista Networks": "ANET",
        "Nokia": "NOK",
    },
    "Datakeskusinfra": {
        "Vertiv": "VRT",
    },
    "Pilvi ja laskentakapasiteetti": {
        "SpaceX": "SPCX",
        "Oracle": "ORCL",
    },
    "Edge AI": {
        "ARM": "ARM",
        "Qualcomm": "QCOM",
    },
    "Hyperskaalaajat": {
        "Google (Alphabet)": "GOOG",
        "Amazon": "AMZN",
    },
    "Robotiikka": {
        "Tesla": "TSLA",
    },
    "Tekoälymallit": {
        "Anthropic": "ANT",
    },
    "Softa ja agentit": {
        "ServiceNow": "NOW",
        "Salesforce": "CRM",
    },
    "Verkkokauppa": {
        "Shopify": "SHOP",
    },
    "Energia": {
        "Wärtsilä": "WRT1V.HE",
        "Constellation Energy": "CEG",
        "Bloom Energy": "BE",
    },
}


def hae_pe_luvut(ticker_obj):
  """Hakee toteutuneen P/E-luvun (trailingPE) ja ennustetun P/E-luvun (forwardPE)."""
  trailing_teksti = "N/A"
  forward_teksti = "N/A"
  try:
    info = ticker_obj.info or {}
    trailing = info.get("trailingPE")
    forward = info.get("forwardPE")
    if isinstance(trailing, (int, float)) and trailing > 0:
      trailing_teksti = f"{trailing:.1f}"
    if isinstance(forward, (int, float)) and forward > 0:
      forward_teksti = f"{forward:.1f}"
  except Exception:
    pass
  return trailing_teksti, forward_teksti


def hae_raportti():
  rivit = [f"**AI-arvoketjun päiväraportti ({datetime.now().strftime('%d.%m.%Y')})**\n"]

  for kategoria, yhtiöt in OSAKKEET.items():
    rivit.append(f"\n**{kategoria}**")
    for nimi, ticker in yhtiöt.items():
      try:
        t = yf.Ticker(ticker)
        # 1 vuoden historia kattaa sekä päivämuutoksen että 12 kk huipun
        data = t.history(period="1y")
        if len(data) >= 2:
          viimeisin = float(data["Close"].iloc[-1])
          edellinen = float(data["Close"].iloc[-2])
          muutos_pros = ((viimeisin - edellinen) / edellinen) * 100
          merkki = "+" if muutos_pros >= 0 else ""

          huippu_12kk = float(data["High"].max())
          ero_huippuun_pros = ((viimeisin - huippu_12kk) / huippu_12kk) * 100 if huippu_12kk > 0 else 0.0
          suhde_huippuun_pros = (viimeisin / huippu_12kk) * 100 if huippu_12kk > 0 else 0.0

          pe_trailing, pe_forward = hae_pe_luvut(t)
          valuutta = "€" if ticker.endswith(".HE") else ("KRW " if ticker.endswith(".KS") else "$")

          rivit.append(
              f"• {nimi} ({ticker}): {valuutta}{viimeisin:.2f} ({merkki}{muutos_pros:.2f}%) | "
              f"12kk: {suhde_huippuun_pros:.1f}% ({ero_huippuun_pros:.1f}% huipusta) | "
              f"P/E: {pe_trailing} (Fwd: {pe_forward})"
          )
        else:
          rivit.append(f"• {nimi} ({ticker}): Dataa ei saatavilla")
      except Exception as e:
        rivit.append(f"• {nimi} ({ticker}): Virhe ({e})")

  return "\n".join(rivit)


def laheta_discordiin(viesti, webhook_url):
  # Jaetaan rivien mukaan, jotta yksittäinen osake- tai kategoriarivi ei katkea keskeltä
  kappale = ""
  for rivi in viesti.splitlines(keepends=True):
    if len(kappale) + len(rivi) > 1900:
      requests.post(webhook_url, json={"content": kappale}, timeout=15)
      kappale = rivi
    else:
      kappale += rivi
  if kappale:
    requests.post(webhook_url, json={"content": kappale}, timeout=15)


if __name__ == "__main__":
  raportti = hae_raportti()
  print(raportti)

  webhook = os.getenv("DISCORD_WEBHOOK_URL")
  if webhook:
    laheta_discordiin(raportti, webhook)
