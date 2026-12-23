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


def hae_raportti():
  rivit = [f"**AI-arvoketjun päiväraportti ({datetime.now().strftime('%d.%m.%Y')})**\n"]

  for kategoria, yhtiöt in OSAKKEET.items():
    rivit.append(f"\n**{kategoria}**")
    for nimi, ticker in yhtiöt.items():
      try:
        # Haetaan 5 päivän historia, jotta saadaan edellisen päätöskurssin muutos
        data = yf.Ticker(ticker).history(period="5d")
        if len(data) >= 2:
          viimeisin = data["Close"].iloc[-1]
          edellinen = data["Close"].iloc[-2]
          muutos_pros = ((viimeisin - edellinen) / edellinen) * 100
          merkki = "+" if muutos_pros >= 0 else ""
          valuutta = "€" if ticker.endswith(".HE") else ("KRW " if ticker.endswith(".KS") else "$")
          rivit.append(f"• {nimi} ({ticker}): {valuutta}{viimeisin:.2f} ({merkki}{muutos_pros:.2f}%)")
        else:
          rivit.append(f"• {nimi} ({ticker}): Dataa ei saatavilla")
      except Exception as e:
        rivit.append(f"• {nimi} ({ticker}): Virhe ({e})")

  return "\n".join(rivit)


def laheta_discordiin(viesti, webhook_url):
  # Discordissa yhden viestin raja on 2000 merkkiä; jaetaan tarvittaessa osiin
  for i in range(0, len(viesti), 1900):
    requests.post(webhook_url, json={"content": viesti[i : i + 1900]})


if __name__ == "__main__":
  raportti = hae_raportti()
  print(raportti)

  # Esimerkki: Lähetys Discord Webhookiin (aseta osoite ympäristömuuttujaan)
  webhook = os.getenv("DISCORD_WEBHOOK_URL")
  if webhook:
    laheta_discordiin(raportti, webhook)
