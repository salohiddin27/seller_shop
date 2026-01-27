# from django.core.management.base import BaseCommand
# from django.db import connection
#
#
# class Command(BaseCommand):
#     help = 'Prints a simple greeting and the current time.'
#
#     def handle(self, *args, **options):
#         cur = connection.cursor()
#         query = "SELECT  row_to_json(main_product) FROM main_product;"
#         cur.execute(query)
#         print(cur.fetchall())
# #