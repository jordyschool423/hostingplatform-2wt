## Open vragen voor het team

Deze punten moeten afgesproken worden voor de integratie, omdat ze bepalen
hoe de onderdelen met elkaar praten.

### Filesystem en API
- [ ] Als de API een nieuwe site aanmaakt, wie maakt dan de map en de
      gebruiker aan op de fileserver? Roept de API het filesystem aan,
      of volgt het filesystem wat de API beslist?
- [ ] Verbinden gebruikers zelf via SFTP om bestanden te uploaden, of
      loopt alles via de API/webserver en verbindt alleen de webserver
      over SSH met de fileserver?
- [ ] Hoe weet het filesystem welke gebruiker bij welke sitemap hoort?

### Webserver en filesystem
- [ ] Hoe leest de webserver de sitebestanden: gedeeld volume/bind mount,
      of over het netwerk via SFTP/NFS?
- [ ] Wat is het vaste mountpad en de mappenstructuur per site waar de
      webserverconfiguratie naar verwijst?
- [ ] Draait PHP per site onder een eigen gebruiker, of onder één
      gedeelde webservergebruiker? Dit bepaalt of sites elkaar kunnen
      bereiken.
- [ ] Krijgt elke gehoste website een eigen container, of delen alle
      websites één container?

### Authenticatie
- [ ] Hoe meldt een gebruiker zich aan bij de API zonder browser,
      bijvoorbeeld via curl of de TUI?
- [ ] Welke claims (gebruiker, rol, permissies) geeft de IdP mee, en
      hoe gebruikt de API die voor logging en toegangscontrole?

### Demo 8 januari
- [ ] Wat is de minimale demo-scope: welke flow moet live werken, en wat
      mag nog handmatig of gesimuleerd zijn?
- [ ] Wanneer doen we een eerste integratiecheck, zodat problemen niet
      pas op 5 januari zichtbaar worden?
