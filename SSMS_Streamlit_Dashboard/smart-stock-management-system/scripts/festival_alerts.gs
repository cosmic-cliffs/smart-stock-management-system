/**
 * Google Apps Script for the Festival Matrix sheet.
 * Expected columns: A Festival, B Date, C Prep Start, ... H Countdown, I Status.
 * Uses Script Properties to avoid sending the same alert every morning.
 */
function checkFestivalAlerts() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName('Festival Matrix');
  if (!sheet) throw new Error('Festival Matrix sheet not found');

  const values = sheet.getDataRange().getValues();
  const props = PropertiesService.getScriptProperties();
  const email = Session.getEffectiveUser().getEmail();
  if (!email) throw new Error('Could not determine recipient email');

  for (let i = 1; i < values.length; i++) {
    const festival = values[i][0];
    const countdown = Number(values[i][7]); // H: Countdown
    const orderQty = values[i][6];          // G: Festival Order Qty
    const status = values[i][8];            // I: Status
    if (!festival || Number.isNaN(countdown) || countdown < 0 || countdown > 28 || status !== 'ORDER NOW') {
      continue;
    }
    {
      const key = `SSMS_${festival}_${values[i][1]}_28DAY`;
      if (props.getProperty(key)) continue;
      MailApp.sendEmail({
        to: email,
        subject: `SSMS alert: ${festival} in ${countdown} days`,
        body: `Review your festival order. Suggested quantity: ${orderQty} units.`
      });
      props.setProperty(key, new Date().toISOString());
    }
  }
}
