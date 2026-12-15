
# vim: set foldmethod=marker fmr=\#—,\#\# :
##

#:::::::::::::::::::::::::::::::::::::::: MailView.py

#———————————————————————————————————————— notes
#
#   uses modules/send_mail.py to actually send
#
#   accepts one POST variable: message
#
#   returns '' if successful
#
#   or returns
#   E1 = missing email or message
#   E2 = message failed blacklist
##
#———————————————————————————————————————— documentation
#
#    The EmailMessage class is initialized with the following parameters
#    (in the given order, if positional arguments are used). All parameters are 
#    optional and can be set at any time prior to calling the send() method.
#
#      subject: The subject line of the email.
#         body: The body text. This should be a plain text message.
#   from_email: The sender’s address. Both fred@example.com and "Fred" <fred@example.com> forms are legal. If omitted, the DEFAULT_FROM_EMAIL setting is used.
#           to: A list or tuple of recipient addresses.
#          bcc: A list or tuple of addresses used in the “Bcc” header when sending the email.
#   connection: An email backend instance. Use this parameter if you want to use the same connection for multiple messages. If omitted, a new connection is created when send() is called.
#  attachments: A list of attachments to put on the message. These can be either MIMEBase instances, or (filename, content, mimetype) triples.
#      headers: A dictionary of extra headers to put on the message. The keys are the header name, values are the header values. It’s up to the caller to ensure header names and values are in the correct format for an email message. The corresponding attribute is extra_headers.
#           cc: A list or tuple of recipient addresses used in the “Cc” header when sending the email.
#     reply_to: A list or tuple of recipient addresses used in the “Reply-To” header when sending the email.
##
#———————————————————————————————————————— import

import re
from django.http import HttpResponse, HttpRequest
from django.shortcuts import get_object_or_404
from svija.models import Section, Settings
from modules import send_mail
##
#———————————————————————————————————————— from send_mail module

import socket
from smtplib import SMTPException
from django.core.mail import get_connection, EmailMessage
##

#:::::::::::::::::::::::::::::::::::::::: main definition

def MailView(request):

#———————————————————————————————————————— get mail settings

  settings  = Settings.objects.filter(enabled=True).first()
  section   = settings.section
  blacklist = ".*[\\|\\^|\\$|\\||\\*|\\+|\\[|\\{|<|>]+.*"
##
#———————————————————————————————————————— check for validity

  if request.method != 'POST':
    response = HttpResponse(0)
    response.status_code = 404
    return response

  message = request.POST.get('message')

  if not message:
    return HttpResponse('E1')

  if re.match(blacklist, message): # special characters needed for passwords
    return HttpResponse('E2')
##
#———————————————————————————————————————— get section from referrer

  # only chooses between the site's own sections, never an address:
  # the client sends the Referer, so it can't be trusted
  referrer = request.META.get('HTTP_REFERER', '') # https://svija.love/en/try

  if referrer.count('/') > 3:
    parts = referrer.split('/')
    referring_code = parts[3]
    ref_section = Section.objects.filter(code=referring_code).first()

    if type(ref_section) is not type(None):
      section = ref_section
##
#———————————————————————————————————————— section-dependent parameters
#
#   recipients come only from the section's settings in Django admin:
#   nothing in the request can add or change one

  frm      = ''
  to       = [section.email]
  cc       = []
  bcc      = [section.bcc] if section.bcc else []
  subject  = section.subject
##
#———————————————————————————————————————— send message

# message = stripQuotes(message) REMOVED TO ALLOW " in passwords
  response = send_mail.send(settings, subject, message, frm, to, cc, bcc,)

  # compatibility with previous version
  if str(response) == '1': response = ''

  return HttpResponse(response)
##

#:::::::::::::::::::::::::::::::::::::::: utility methods

#———————————————————————————————————————— stripQuotes(str)

def stripQuotes(str):
  str = re.sub('"', "''", str)
  str = re.sub("'", "’" , str)
  str = re.sub("`", "’" , str)
  return str
##

#:::::::::::::::::::::::::::::::::::::::: fin

