


# -*- coding: utf-8 -*-
"""
Релизно-тестовый шаблон Discord-бота (discord.py) с подробными комментариями.
— Читает конфиг из переменных окружения (устанавливаются у тебя через _set_envs.pth)
— Автозагрузка когов из папки COGS_DIR
— Безопасная локальная (guild) синхронизация слэш-команд: НЕТ глобальной sync по умолчанию
— Набор owner-команд для hot-reload когов: !load / !unload / !reload

ВАЖНО:
    Чтобы новая версия бота не пересекалась со старыми серверами, используй DISCORD_DEBUG_GUILD_ID.
    Если эта переменная не установлена — бот НЕ будет выполнять глобальную синхронизацию slash-команд.
"""

# import os
# import sys
# import logging
# import asyncio
# from typing import Optional
# import discord
# from discord.ext import commands

# # ========= Конфиг из переменных окружения =========
# TOKEN: Optional[str] = os.getenv("DISCORD_TOKEN")                  # Токен бота. Обязателен.
# PREFIX: str = os.getenv("DISCORD_PREFIX", "!")                     # Префикс текстовых команд. По умолчанию — "!".
# OWNER_ID: Optional[int] = int(os.getenv("DISCORD_OWNER_ID", "0")) or None  # ID владельца для owner-команд. Опционально.
# DEBUG_GUILD_ID: Optional[int] = int(os.getenv("DISCORD_DEBUG_GUILD_ID", "0")) or None  # ID тестового сервера для /команд
# COGS_DIR: str = os.getenv("COGS_DIR", "cogs")                      # Папка с когами. Можно переопределить.

# # Если токен не задан — сразу аварийно останавливаем бота
# if not TOKEN:
#     raise RuntimeError(
#         "Переменная окружения DISCORD_TOKEN не установлена. "
#         "Убедись, что _set_envs.pth выставляет os.environ['DISCORD_TOKEN']."
#     )

# # ========= Логи =========
# # Настраиваем формат логов: время | уровень | имя логгера: сообщение
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s | %(levelname)s | %(name)s: %(message)s"
# )
# log = logging.getLogger("bot")

# # ========= Интенты =========
# # Интенты — это фильтр событий, которые Discord будет присылать боту
# intents = discord.Intents.default()
# intents.message_content = True  # Доступ к тексту сообщений (нужен для префиксных команд)
# # Если нужно работать с участниками (роли, ники) — включи:
# # intents.members = True

# # ========= Экземпляр бота =========
# bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# # Пример простой slash-команды (будет работать только после sync)
# @bot.tree.command(name="ping", description="Проверка доступности бота")
# async def ping_slash(interaction: discord.Interaction):
#     await interaction.response.send_message("Pong! 🏓")

# # ========= Вспомогательная загрузка когов =========
# async def load_cogs():
#     """
#     Загружает все .py файлы из папки COGS_DIR как расширения (extensions).
#     Требование: каждый ког должен иметь async def setup(bot): await bot.add_cog(...)
#     """
#     if not os.path.isdir(COGS_DIR):
#         log.warning("Папка с когами '%s' не найдена. Пропускаю загрузку.", COGS_DIR)
#         return

#     for fname in os.listdir(COGS_DIR):
#         # Берём только обычные .py-файлы и игнорируем _служебные
#         if not fname.endswith(".py") or fname.startswith("_"):
#             continue
#         # Формируем имя модуля (например: cogs.example)
#         ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{fname[:-3]}"
#         try:
#             await bot.load_extension(ext)
#             log.info("✅ Загружен cog: %s", ext)
#         except Exception as e:
#             log.exception("❌ Не удалось загрузить %s: %s", ext, e)

# # ========= События =========
# @bot.event
# async def on_ready():
#     """
#     Запускается один раз, когда бот подключился к Discord.
#     Здесь выполняется синхронизация slash-команд.
#     """
#     log.info("Бот запущен как %s (ID: %s)", bot.user, bot.user.id)

#     if DEBUG_GUILD_ID:
#         # Мгновенная регистрация команд только на одном тестовом сервере
#         try:
#             guild = discord.Object(id=DEBUG_GUILD_ID)
#             bot.tree.copy_global_to(guild=guild)
#             await bot.tree.sync(guild=guild)
#             log.info("🔄 Слэш-команды синхронизированы для guild=%s", DEBUG_GUILD_ID)
#         except Exception:
#             log.exception("Не удалось синхронизировать app-команды (guild)")
#     else:
#         # Глобальную синхронизацию не делаем, чтобы не трогать другие сервера
#         log.warning(
#             "DEBUG_GUILD_ID не задан — глобальная синхронизация отключена. "
#             "Новая версия не затронет другие сервера."
#         )

# # ========= Owner-only утилиты (hot-reload) =========
# def is_owner():
#     """
#     Декоратор, который разрешает выполнение команды только владельцу бота.
#     Проверяет по OWNER_ID (если задан), иначе использует bot.is_owner().
#     """
#     async def predicate(ctx: commands.Context):
#         if OWNER_ID is not None:
#             return ctx.author.id == OWNER_ID
#         return await bot.is_owner(ctx.author)
#     return commands.check(predicate)

# @bot.command(name="reload")
# @is_owner()
# async def reload_cog(ctx: commands.Context, name: str):
#     """Перезагружает указанный ког без рестарта бота."""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     try:
#         await bot.unload_extension(ext)
#     except commands.ExtensionNotLoaded:
#         pass
#     await bot.load_extension(ext)
#     await ctx.reply(f"♻️ Перезагружен: `{ext}`")

# @bot.command(name="load")
# @is_owner()
# async def load_cog(ctx: commands.Context, name: str):
#     """Загружает новый ког по имени."""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     await bot.load_extension(ext)
#     await ctx.reply(f"✅ Загружен: `{ext}`")

# @bot.command(name="unload")
# @is_owner()
# async def unload_cog(ctx: commands.Context, name: str):
#     """Выгружает ког по имени."""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     await bot.unload_extension(ext)
#     await ctx.reply(f"🧹 Выгружен: `{ext}`")

# # ========= Точка входа =========
# async def main():
#     """
#     Основная функция запуска:
#       1) Загружает коги
#       2) Запускает бота
#     """
#     async with bot:
#         await load_cogs()
#         await bot.start(TOKEN)

# if __name__ == "__main__":
#     try:
#         asyncio.run(main())
#     except KeyboardInterrupt:
#         log.info("Остановка по Ctrl+C")
#         sys.exit(0)


########################################################################################################################################################
# # -*- coding: utf-8 -*-
# """
# Discord-бот с гибридными командами (slash + префикс) и моментальной синхронизацией на тестовом сервере.
# Использует переменные окружения (_set_envs.pth):
# - DISCORD_TOKEN
# - DISCORD_PREFIX
# - DISCORD_OWNER_ID
# - DISCORD_DEBUG_GUILD_ID
# - COGS_DIR
# """

# import os
# import sys
# import logging
# import asyncio
# from typing import Optional
# import discord
# from discord.ext import commands

# # ========= Конфиг из переменных окружения =========
# TOKEN: Optional[str] = os.getenv("DISCORD_TOKEN")                  # Токен бота
# PREFIX: str = os.getenv("DISCORD_PREFIX", "!")                     # Префикс команд
# OWNER_ID: Optional[int] = int(os.getenv("DISCORD_OWNER_ID", "0")) or None  # ID владельца
# DEBUG_GUILD_ID: Optional[int] = int(os.getenv("DISCORD_DEBUG_GUILD_ID", "0")) or None  # ID тестового сервера
# COGS_DIR: str = os.getenv("COGS_DIR", "cogs")                      # Папка с когами

# if not TOKEN:
#     raise RuntimeError("❌ Переменная окружения DISCORD_TOKEN не установлена.")

# # ========= Логи =========
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s | %(levelname)s | %(name)s: %(message)s"
# )
# log = logging.getLogger("bot")

# # ========= Интенты =========
# intents = discord.Intents.default()
# intents.message_content = True  # нужно для префиксных команд

# # ========= Экземпляр бота =========
# # help_command=None — отключаем стандартную команду help
# bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)


# # ========= Пример простой slash-команды =========
# @bot.tree.command(
#     name="ping",
#     description="Проверка доступности бота",
#     guild=discord.Object(id=DEBUG_GUILD_ID) if DEBUG_GUILD_ID else None
# )
# async def ping_slash(interaction: discord.Interaction):
#     """Проверка ответа бота (slash-команда)"""
#     await interaction.response.send_message("Pong! 🏓")


# # ========= Гибридная команда help =========
# @bot.hybrid_command(
#     name="help",
#     description="Показать список всех команд бота",
#     guild=discord.Object(id=DEBUG_GUILD_ID) if DEBUG_GUILD_ID else None
# )
# async def help_hybrid(ctx: commands.Context):
#     """Выводит список всех доступных команд (slash + префиксные) в виде embed"""

#     embed = discord.Embed(
#         title="📜 Список команд",
#         description=f"Префикс бота: `{PREFIX}`\n"
#                     f"Можно использовать `/команда` или `{PREFIX}команда`.\n",
#         color=discord.Color.blue()
#     )
#     embed.set_footer(text=f"Вызвал: {ctx.author}", icon_url=ctx.author.display_avatar.url)

#     # Slash-команды
#     slash_cmds = [
#         f"/{cmd.name} — {cmd.description or 'без описания'}"
#         for cmd in ctx.bot.tree.get_commands()
#     ]
#     if slash_cmds:
#         embed.add_field(name="🖱 Slash-команды", value="\n".join(slash_cmds), inline=False)

#     # Гибридные команды (кроме help)
#     hybrid_cmds = [
#         f"/{cmd.name} или {ctx.prefix}{cmd.name} — {cmd.description or cmd.help or 'без описания'}"
#         for cmd in ctx.bot.commands
#         if isinstance(cmd, commands.HybridCommand) and cmd.name != "help"
#     ]
#     if hybrid_cmds:
#         embed.add_field(name="🔄 Гибридные команды", value="\n".join(hybrid_cmds), inline=False)

#     # Префиксные команды (кроме help)
#     prefix_cmds = [
#         f"{PREFIX}{cmd.name} — {cmd.help or 'без описания'}"
#         for cmd in ctx.bot.commands
#         if not isinstance(cmd, commands.HybridCommand) and cmd.name != "help"
#     ]
#     if prefix_cmds:
#         embed.add_field(name="⌨ Префиксные команды", value="\n".join(prefix_cmds), inline=False)

#     # Ответ: приватно для slash, публично для префикса
#     if hasattr(ctx, "interaction") and ctx.interaction:
#         await ctx.interaction.response.send_message(embed=embed, ephemeral=True)
#     else:
#         await ctx.send(embed=embed)


# # ========= Загрузка когов =========
# async def load_cogs():
#     """Загружает все .py файлы из папки COGS_DIR как расширения"""
#     if not os.path.isdir(COGS_DIR):
#         log.warning("Папка с когами '%s' не найдена.", COGS_DIR)
#         return

#     for fname in os.listdir(COGS_DIR):
#         if not fname.endswith(".py") or fname.startswith("_"):
#             continue
#         ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{fname[:-3]}"
#         try:
#             await bot.load_extension(ext)
#             log.info("✅ Загружен cog: %s", ext)
#         except Exception as e:
#             log.exception("❌ Не удалось загрузить %s: %s", ext, e)


# # ========= События =========
# @bot.event
# async def on_ready():
#     """Вызывается при подключении бота к Discord"""
#     log.info("Бот запущен как %s (ID: %s)", bot.user, bot.user.id)

#     # Мгновенная синхронизация команд на тестовом сервере
#     if DEBUG_GUILD_ID:
#         try:
#             guild = discord.Object(id=DEBUG_GUILD_ID)
#             bot.tree.copy_global_to(guild=guild)
#             await bot.tree.sync(guild=guild)
#             log.info("🔄 Синхронизировал команды для guild=%s", DEBUG_GUILD_ID)
#         except Exception:
#             log.exception("Не удалось синхронизировать команды")
#     else:
#         log.warning("DEBUG_GUILD_ID не задан — команды будут глобальными (могут появиться не сразу)")


# # ========= Ограничение на команды владельца =========
# def is_owner():
#     """Декоратор, который разрешает выполнение команды только владельцу бота"""
#     async def predicate(ctx: commands.Context):
#         if OWNER_ID is not None:
#             return ctx.author.id == OWNER_ID
#         return await bot.is_owner(ctx.author)
#     return commands.check(predicate)


# # ========= Команды управления когами =========
# @bot.command(name="reload")
# @is_owner()
# async def reload_cog(ctx: commands.Context, name: str):
#     """Перезагружает указанный ког"""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     try:
#         await bot.unload_extension(ext)
#     except commands.ExtensionNotLoaded:
#         pass
#     await bot.load_extension(ext)
#     await ctx.reply(f"♻️ Перезагружен: `{ext}`")

# @bot.command(name="load")
# @is_owner()
# async def load_cog(ctx: commands.Context, name: str):
#     """Загружает ког"""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     await bot.load_extension(ext)
#     await ctx.reply(f"✅ Загружен: `{ext}`")

# @bot.command(name="unload")
# @is_owner()
# async def unload_cog(ctx: commands.Context, name: str):
#     """Выгружает ког"""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     await bot.unload_extension(ext)
#     await ctx.reply(f"🧹 Выгружен: `{ext}`")


# # ========= Точка входа =========
# async def main():
#     """Основная функция запуска"""
#     async with bot:
#         await load_cogs()
#         await bot.start(TOKEN)

# if __name__ == "__main__":
#     try:
#         asyncio.run(main())
#     except KeyboardInterrupt:
#         log.info("Остановка по Ctrl+C")
#         sys.exit(0)



##########################################################################################################################################################################
###########################################################################################################################################################################

# """
# Discord-бот с гибридными командами (slash + префикс) и моментальной синхронизацией на тестовом сервере.
# """

# import os
# import sys
# import logging
# import asyncio
# from typing import Optional
# import discord
# from discord.ext import commands

# # ========= Конфиг =========
# TOKEN: Optional[str] = os.getenv("DISCORD_TOKEN")
# PREFIX: str = os.getenv("DISCORD_PREFIX", "!")
# OWNER_ID: Optional[int] = int(os.getenv("DISCORD_OWNER_ID", "0")) or None
# DEBUG_GUILD_ID: Optional[int] = int(os.getenv("DISCORD_DEBUG_GUILD_ID", "0")) or None
# COGS_DIR: str = os.getenv("COGS_DIR", "cogs")

# if not TOKEN:
#     raise RuntimeError("❌ Переменная окружения DISCORD_TOKEN не установлена.")

# # ========= Логи =========
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s | %(levelname)s | %(name)s: %(message)s"
# )
# log = logging.getLogger("bot")

# # ========= Интенты =========
# intents = discord.Intents.default()
# intents.message_content = True

# # ========= Класс бота с автосинхронизацией =========
# class MyBot(commands.Bot):
#     async def setup_hook(self):
#         """Вызывается до on_ready(), здесь грузим коги и синхронизируем команды"""
#         await load_cogs(self)

#         # Синхронизация всех команд
#         if DEBUG_GUILD_ID:
#             guild_obj = discord.Object(id=DEBUG_GUILD_ID)
#             self.tree.copy_global_to(guild=guild_obj)
#             await self.tree.sync(guild=guild_obj)
#             log.info("🔄 Синхронизировал команды для guild=%s", DEBUG_GUILD_ID)
#         else:
#             await self.tree.sync()
#             log.info("🌍 Синхронизировал глобальные команды")

# # ========= Экземпляр бота =========
# bot = MyBot(command_prefix=PREFIX, intents=intents, help_command=None)


# # ========= Пример простой slash-команды =========
# @bot.tree.command(
#     name="ping",
#     description="Проверка доступности бота",
#     guild=discord.Object(id=DEBUG_GUILD_ID) if DEBUG_GUILD_ID else None
# )
# @commands.guild_only()  # <-- только в гильдиях
# async def ping_slash(interaction: discord.Interaction):
#     await interaction.response.send_message("Pong! 🏓")


# # ========= Гибридная команда help =========
# @bot.hybrid_command(
#     name="help",
#     description="Показать список всех команд бота",
#     guild=discord.Object(id=DEBUG_GUILD_ID) if DEBUG_GUILD_ID else None
# )

# @commands.guild_only()  # <-- только в гильдиях
# async def help_hybrid(ctx: commands.Context):
#     """Выводит список всех доступных команд (slash + префиксные) в виде embed"""

#     embed = discord.Embed(
#         title="📜 Список команд",
#         description=f"Префикс бота: `{PREFIX}`\n"
#                     f"Можно использовать `/команда` или `{PREFIX}команда`.\n",
#         color=discord.Color.blue()
#     )
#     embed.set_footer(text=f"Вызвал: {ctx.author}", icon_url=ctx.author.display_avatar.url)

#     # Slash-команды
#     slash_cmds = [
#         f"/{cmd.name} — {cmd.description or 'без описания'}"
#         for cmd in ctx.bot.tree.get_commands()
#     ]
#     if slash_cmds:
#         embed.add_field(name="🖱 Slash-команды", value="\n".join(slash_cmds), inline=False)

#     # Гибридные команды (кроме help)
#     hybrid_cmds = [
#         f"{PREFIX}{cmd.name} или /{cmd.name} — {cmd.description or cmd.help or 'без описания'}"
#         for cmd in ctx.bot.commands
#         if isinstance(cmd, commands.HybridCommand) and cmd.name != "help"
#     ]
#     if hybrid_cmds:
#         embed.add_field(name="🔄 Гибридные команды", value="\n".join(hybrid_cmds), inline=False)

#     # Префиксные команды (кроме help)
#     prefix_cmds = [
#         f"{PREFIX}{cmd.name} — {cmd.help or 'без описания'}"
#         for cmd in ctx.bot.commands
#         if not isinstance(cmd, commands.HybridCommand) and cmd.name != "help"
#     ]
#     if prefix_cmds:
#         embed.add_field(name="⌨ Префиксные команды", value="\n".join(prefix_cmds), inline=False)

#     # Ответ: приватно для slash, публично для префикса
#     if hasattr(ctx, "interaction") and ctx.interaction:
#         await ctx.interaction.response.send_message(embed=embed, ephemeral=True)
#     else:
#         await ctx.send(embed=embed)


# # ========= Загрузка когов =========
# async def load_cogs(bot_instance: commands.Bot):
#     if not os.path.isdir(COGS_DIR):
#         log.warning("Папка с когами '%s' не найдена.", COGS_DIR)
#         return

#     for fname in os.listdir(COGS_DIR):
#         if not fname.endswith(".py") or fname.startswith("_"):
#             continue
#         ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{fname[:-3]}"
#         try:
#             await bot_instance.load_extension(ext)
#             log.info("✅ Загружен cog: %s", ext)
#         except Exception as e:
#             log.exception("❌ Не удалось загрузить %s: %s", ext, e)


# # ========= on_ready =========
# @bot.event
# async def on_ready():
#     log.info("Бот запущен как %s (ID: %s)", bot.user, bot.user.id)


# # ========= Запуск =========
# if __name__ == "__main__":
#     try:
#         bot.run(TOKEN)
#     except KeyboardInterrupt:
#         log.info("Остановка по Ctrl+C")
#         sys.exit(0)



# import os
# import sys
# import logging
# import asyncio
# from typing import Optional
# import discord
# from discord import app_commands
# from discord.ext import commands

# # ========= Конфиг =========
# TOKEN: Optional[str] = os.getenv("DISCORD_TOKEN")
# PREFIX: str = os.getenv("DISCORD_PREFIX", "!")
# OWNER_ID: Optional[int] = int(os.getenv("DISCORD_OWNER_ID", "0")) or None
# DEBUG_GUILD_ID: Optional[int] = int(os.getenv("DISCORD_DEBUG_GUILD_ID", "0")) or None
# COGS_DIR: str = os.getenv("COGS_DIR", "cogs")

# if not TOKEN:
#     raise RuntimeError("❌ DISCORD_TOKEN не установлена.")

# # ========= Логи =========
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s | %(levelname)s | %(name)s: %(message)s"
# )
# log = logging.getLogger("bot")

# # ========= Интенты =========
# intents = discord.Intents.default()
# intents.message_content = True  # для префиксных/админских команд

# # ========= Утилита: область регистрации команд =========
# DEV_GUILD = discord.Object(id=DEBUG_GUILD_ID) if DEBUG_GUILD_ID else None
# GUILD_KW = {"guild": DEV_GUILD} if DEV_GUILD else {}  # параметр для декораторов

# # ========= Бот с setup_hook =========
# class MyBot(commands.Bot):
#     async def setup_hook(self):
#         # 1) Загружаем коги ДО синхры
#         await load_cogs(self)

#         # 2) Синхронизируем РОВНО ОДИН РАЗ
#         try:
#             if DEV_GUILD:
#                 await self.tree.sync(guild=DEV_GUILD)   # мгновенно и стабильно только в dev‑гильдии
#                 log.info("🔄 Синхронизировал команды для DEV guild=%s", DEV_GUILD.id)
#             else:
#                 await self.tree.sync()                  # глобально (в Discord может занять время)
#                 log.info("🌍 Синхронизировал глобальные команды")
#         except Exception:
#             log.exception("Не удалось синхронизировать команды в setup_hook")

# bot = MyBot(command_prefix=PREFIX, intents=intents, help_command=None)

# # ========= Чек владельца =========
# def is_owner():
#     async def predicate(ctx: commands.Context):
#         if OWNER_ID is not None:
#             return ctx.author.id == OWNER_ID
#         return await bot.is_owner(ctx.author)
#     return commands.check(predicate)

# # ========= Slash: ping (только в гильдиях) =========
# @bot.tree.command(name="ping", description="Проверка доступности бота", **GUILD_KW)
# @app_commands.guild_only()
# async def ping_slash(interaction: discord.Interaction):
#     await interaction.response.send_message("Pong! 🏓")

# # ========= Slash: help (только в гильдиях, оформление как у тебя) =========
# @bot.tree.command(name="help", description="Показать список всех команд бота", **GUILD_KW)
# @app_commands.guild_only()
# async def help_slash(interaction: discord.Interaction):
#     """Выводит список всех доступных команд (slash + префиксные) в виде embed"""

#     # В DEV команды зарегистрированы гильдейски; в PROD — глобально.
#     scope = interaction.guild if interaction.guild else None
#     slash_cmds_list = bot.tree.get_commands(guild=scope) or bot.tree.get_commands()

#     embed = discord.Embed(
#         title="📜 Список команд",
#         description=(
#             f"Префикс бота: `{PREFIX}`\n"
#             f"Можно использовать `/команда` или `{PREFIX}команда`.\n"
#         ),
#         color=discord.Color.blue()
#     )
#     embed.set_footer(text=f"Вызвал: {interaction.user}", icon_url=interaction.user.display_avatar.url)

#     # Slash-команды
#     slash_cmds = [
#         f"/{cmd.name} — {cmd.description or 'без описания'}"
#         for cmd in sorted(slash_cmds_list, key=lambda c: c.name)
#     ]
#     if slash_cmds:
#         embed.add_field(name="🖱 Slash-команды", value="\n".join(slash_cmds), inline=False)

#     # Гибридные (если появятся в когах; help сам не гибридный)
#     hybrid_cmds = [
#         f"/{cmd.name} или {PREFIX}{cmd.name} — {cmd.description or cmd.help or 'без описания'}"
#         for cmd in bot.commands
#         if isinstance(cmd, commands.HybridCommand) and cmd.name != "help"
#     ]
#     if hybrid_cmds:
#         embed.add_field(name="🔄 Гибридные команды", value="\n".join(hybrid_cmds), inline=False)

#     # Префиксные команды (кроме help)
#     prefix_cmds = [
#         f"{PREFIX}{cmd.name} — {cmd.help or 'без описания'}"
#         for cmd in bot.commands
#         if not isinstance(cmd, commands.HybridCommand) and cmd.name != "help"
#     ]
#     if prefix_cmds:
#         embed.add_field(name="⌨ Префиксные команды", value="\n".join(prefix_cmds), inline=False)

#     await interaction.response.send_message(embed=embed, ephemeral=True)

# # ========= Префикс: управление когами (только владелец, только в гильдиях) =========
# @bot.command(name="reload")
# @commands.guild_only()
# @is_owner()
# async def reload_cog(ctx: commands.Context, name: str):
#     """Перезагружает указанный ког"""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     try:
#         await bot.unload_extension(ext)
#     except commands.ExtensionNotLoaded:
#         pass
#     await bot.load_extension(ext)
#     await ctx.reply(f"♻️ Перезагружен: `{ext}`")

# @bot.command(name="load")
# @commands.guild_only()
# @is_owner()
# async def load_cog(ctx: commands.Context, name: str):
#     """Загружает ког"""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     await bot.load_extension(ext)
#     await ctx.reply(f"✅ Загружен: `{ext}`")

# @bot.command(name="unload")
# @commands.guild_only()
# @is_owner()
# async def unload_cog(ctx: commands.Context, name: str):
#     """Выгружает ког"""
#     ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{name}"
#     await bot.unload_extension(ext)
#     await ctx.reply(f"🧹 Выгружен: `{ext}`")

# # ========= Хендлер ошибок slash в ЛС =========
# @bot.tree.error
# async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
#     if isinstance(error, app_commands.NoPrivateMessage):
#         msg = "Эта команда доступна только на сервере."
#         if interaction.response.is_done():
#             await interaction.followup.send(msg, ephemeral=True)
#         else:
#             await interaction.response.send_message(msg, ephemeral=True)

# # ========= Диагностика слэш-команд (только владелец) =========
# @bot.command(name="inspect_cmds")
# @commands.guild_only()
# @is_owner()
# async def inspect_cmds(ctx: commands.Context):
#     """Показывает состояние слэш-команд (гильдейских и глобальных) и права в канале"""
#     guild = ctx.guild
#     # 1) Что видит API (фактическая регистрация на стороне Discord)
#     guild_api = await bot.tree.fetch_commands(guild=guild)
#     global_api = await bot.tree.fetch_commands()
#     # 2) Что у нас в локальном дереве прямо сейчас
#     guild_local = bot.tree.get_commands(guild=guild) or []
#     global_local = bot.tree.get_commands() or []
#     # 3) Права приложения в канале
#     app_perms = ctx.channel.permissions_for(guild.me)
#     use_app_cmds = getattr(app_perms, "use_application_commands", None)

#     lines = [
#         f"🧩 Guild API: {len(guild_api)}",
#         "    " + ", ".join(f"/{c.name}" for c in guild_api) if guild_api else "    —",
#         f"🌍 Global API: {len(global_api)}",
#         "    " + ", ".join(f"/{c.name}" for c in global_api) if global_api else "    —",
#         f"🧭 Guild LOCAL: {len(guild_local)}",
#         "    " + ", ".join(f"/{c.name}" for c in guild_local) if guild_local else "    —",
#         f"📦 Global LOCAL: {len(global_local)}",
#         "    " + ", ".join(f"/{c.name}" for c in global_local) if global_local else "    —",
#         f"🔐 use_application_commands (в этом канале): {use_app_cmds}",
#     ]
#     await ctx.reply("**INSPECT**\n" + "\n".join(lines))

# @bot.command(name="sync_guild")
# @commands.guild_only()
# @is_owner()
# async def sync_guild(ctx: commands.Context):
#     """Пересинхронизирует команды для текущей гильдии"""
#     await bot.tree.sync(guild=ctx.guild)
#     await ctx.reply("🔄 Пересинхронизировал команды **для этой гильдии**.")

# @bot.command(name="sync_global")
# @commands.guild_only()
# @is_owner()
# async def sync_global(ctx: commands.Context):
#     """Пересинхронизирует команды глобально"""
#     await bot.tree.sync()
#     await ctx.reply("🌍 Выполнил **глобальную** синхронизацию команд.")


# # ========= Загрузка когов =========
# async def load_cogs(bot_instance: commands.Bot):
#     if not os.path.isdir(COGS_DIR):
#         log.warning("Папка с когами '%s' не найдена.", COGS_DIR)
#         return
#     for fname in os.listdir(COGS_DIR):
#         if not fname.endswith(".py") or fname.startswith("_"):
#             continue
#         ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{fname[:-3]}"
#         try:
#             await bot_instance.load_extension(ext)
#             log.info("✅ Загружен cog: %s", ext)
#         except Exception as e:
#             log.exception("❌ Не удалось загрузить %s: %s", ext, e)

# # ========= on_ready (без повторной sync!) =========
# @bot.event
# async def on_ready():
#     log.info("Бот запущен как %s (ID: %s)", bot.user, bot.user.id)

# # ========= Точка входа =========
# async def main():
#     async with bot:
#         await bot.start(TOKEN)

# if __name__ == "__main__":
#     try:
#         asyncio.run(main())
#     except KeyboardInterrupt:
#         log.info("Остановка по Ctrl+C")
#         sys.exit(0)


# import os
# import sys
# import logging
# import asyncio
# from typing import Optional
# import discord
# from discord import app_commands
# from discord.ext import commands

# # ========= Конфиг =========
# TOKEN: Optional[str] = os.getenv("DISCORD_TOKEN")
# PREFIX: str = os.getenv("DISCORD_PREFIX", "!")
# OWNER_ID: Optional[int] = int(os.getenv("DISCORD_OWNER_ID", "0")) or None
# DEBUG_GUILD_ID: Optional[int] = int(os.getenv("DISCORD_DEBUG_GUILD_ID", "0")) or None
# COGS_DIR: str = os.getenv("COGS_DIR", "cogs")

# if not TOKEN:
#     raise RuntimeError("❌ DISCORD_TOKEN не установлена.")

# # ========= Логи =========
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s | %(levelname)s | %(name)s: %(message)s",
#     handlers=[
#         logging.StreamHandler(),
#         logging.FileHandler('bot.log', encoding='utf-8')
#     ]
# )
# log = logging.getLogger("bot")

# # ========= Интенты =========
# intents = discord.Intents.default()
# intents.message_content = True

# # ========= Бот с улучшенной синхронизацией =========
# class MyBot(commands.Bot):
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.synced = False
#         self.initial_sync = False

#     async def setup_hook(self):
#         await load_cogs(self)
#         if not self.initial_sync:
#             await self.safe_sync()
#             self.initial_sync = True

#     async def safe_sync(self):
#         """Безопасная синхронизация с обработкой ограничений API"""
#         max_retries = 3
#         for attempt in range(max_retries):
#             try:
#                 if DEBUG_GUILD_ID:
#                     guild = discord.Object(id=DEBUG_GUILD_ID)
#                     await self.tree.sync(guild=guild)
#                     log.info(f"🔄 Команды синхронизированы для гильдии {DEBUG_GUILD_ID} (попытка {attempt + 1})")
#                 else:
#                     await self.tree.sync()
#                     log.info(f"🌍 Глобальные команды синхронизированы (попытка {attempt + 1})")
#                 self.synced = True
#                 break
#             except discord.HTTPException as e:
#                 if e.status == 429:
#                     wait_time = e.retry_after + 2
#                     log.warning(f"⚠ Ограничение API, жду {wait_time:.1f} сек...")
#                     await asyncio.sleep(wait_time)
#                 else:
#                     log.error(f"❌ Ошибка синхронизации: {e}")
#                     if attempt == max_retries - 1:
#                         log.error("Не удалось синхронизировать команды после нескольких попыток")

# bot = MyBot(command_prefix=PREFIX, intents=intents, help_command=None)

# # ========= Обработчики событий =========
# @bot.event
# async def on_connect():
#     log.info("Подключение к Discord установлено")
#     if not bot.synced:
#         await bot.safe_sync()

# @bot.event
# async def on_resumed():
#     log.info("Соединение с Discord восстановлено")
#     await bot.safe_sync()

# @bot.event
# async def on_ready():
#     log.info(f"Бот готов: {bot.user.name} (ID: {bot.user.id})")
#     log.info(f"Количество серверов: {len(bot.guilds)}")
#     if not bot.synced:
#         await bot.safe_sync()

# # ========= Команды =========
# @bot.tree.command(name="ping", description="Проверка работоспособности бота")
# @app_commands.guild_only()
# async def ping(interaction: discord.Interaction):
#     """Проверка пинга бота"""
#     latency = round(bot.latency * 1000)
#     await interaction.response.send_message(
#         f"🏓 Pong! Задержка: {latency}мс",
#         ephemeral=True
#     )

# @bot.tree.command(name="help", description="Показать список команд")
# @app_commands.guild_only()
# async def help_cmd(interaction: discord.Interaction):
#     """Справка по командам бота"""
#     try:
#         embed = discord.Embed(
#             title="📜 Доступные команды",
#             description=f"Префикс бота: `{PREFIX}`",
#             color=discord.Color.blue()
#         )
        
#         # Slash-команды
#         commands_list = await bot.tree.fetch_commands(guild=interaction.guild)
#         if commands_list:
#             cmd_text = "\n".join(f"• `/{cmd.name}` - {cmd.description}" for cmd in commands_list)
#             embed.add_field(name="Слэш-команды", value=cmd_text, inline=False)
        
#         # Префиксные команды
#         if bot.commands:
#             cmd_text = "\n".join(f"• `{PREFIX}{cmd.name}` - {cmd.help or 'Без описания'}" 
#                                for cmd in bot.commands if not cmd.hidden)
#             embed.add_field(name="Префиксные команды", value=cmd_text, inline=False)
        
#         await interaction.response.send_message(embed=embed, ephemeral=True)
#     except Exception as e:
#         log.error(f"Ошибка в команде help: {e}")
#         await interaction.response.send_message(
#             "⚠ Произошла ошибка при получении списка команд",
#             ephemeral=True
#         )

# # ========= Управление ботами =========
# @bot.command(name="sync")
# @commands.is_owner()
# async def sync_commands(ctx: commands.Context):
#     """Синхронизировать команды (только для владельца)"""
#     msg = await ctx.send("🔄 Синхронизация команд...")
#     await bot.safe_sync()
#     await msg.edit(content="✅ Команды успешно синхронизированы")

# @bot.command(name="reload")
# @commands.is_owner()
# async def reload_cogs(ctx: commands.Context):
#     """Перезагрузить все коги (только для владельца)"""
#     msg = await ctx.send("🔄 Перезагрузка когов...")
#     for ext in list(bot.extensions):
#         await bot.reload_extension(ext)
#     await bot.safe_sync()
#     await msg.edit(content=f"✅ Перезагружено {len(bot.extensions)} когов")

# # ========= Загрузка когов =========
# async def load_cogs(bot_instance: commands.Bot):
#     if not os.path.isdir(COGS_DIR):
#         log.warning(f"Директория когов '{COGS_DIR}' не найдена")
#         return

#     loaded = []
#     for filename in os.listdir(COGS_DIR):
#         if filename.endswith(".py") and not filename.startswith("_"):
#             cog_name = f"{COGS_DIR.replace('/', '.')}.{filename[:-3]}"
#             try:
#                 await bot_instance.load_extension(cog_name)
#                 loaded.append(cog_name)
#             except Exception as e:
#                 log.error(f"❌ Ошибка загрузки {cog_name}: {e}")

#     if loaded:
#         log.info(f"✅ Успешно загружены коги: {', '.join(loaded)}")
#     else:
#         log.warning("⚠ Не загружено ни одного кога")

# # ========= Запуск =========
# async def main():
#     async with bot:
#         try:
#             await bot.start(TOKEN)
#         except discord.LoginFailure:
#             log.critical("Неверный токен бота")
#             sys.exit(1)
#         except KeyboardInterrupt:
#             log.info("Остановка по запросу пользователя")
#         except Exception as e:
#             log.critical(f"Критическая ошибка: {e}")
#             sys.exit(1)

# if __name__ == "__main__":
#     asyncio.run(main())



# import os
# import sys
# import logging
# import asyncio
# from typing import Optional, List
# import discord
# from discord import app_commands
# from discord.ext import commands

# # ========= Конфиг =========
# TOKEN: Optional[str] = os.getenv("DISCORD_TOKEN")
# PREFIX: str = os.getenv("DISCORD_PREFIX", "!")
# OWNER_ID: Optional[int] = int(os.getenv("DISCORD_OWNER_ID", "0")) or None
# COGS_DIR: str = os.getenv("COGS_DIR", "cogs")

# # Список разрешённых гильдий
# GUILD_IDS: List[int] = list(map(int, os.getenv("DISCORD_ALLOWED_GUILDS", "").split(","))) if os.getenv("DISCORD_ALLOWED_GUILDS") else []

# if not TOKEN:
#     raise RuntimeError("❌ DISCORD_TOKEN не установлена.")
# if not GUILD_IDS:
#     raise RuntimeError("❌ Не указан список гильдий в DISCORD_ALLOWED_GUILDS.")

# # ========= Логи =========
# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s | %(levelname)s | %(name)s: %(message)s",
#     handlers=[
#         logging.StreamHandler(),
#         logging.FileHandler('bot.log', encoding='utf-8')
#     ]
# )
# log = logging.getLogger("bot")

# # ========= Интенты =========
# intents = discord.Intents.default()
# intents.message_content = True

# # ========= Бот =========
# class MyBot(commands.Bot):
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.synced = False

#     async def setup_hook(self):
#         await load_cogs(self)
#         await self.safe_sync()

#     async def safe_sync(self):
#         """Синхронизация команд только для разрешённых гильдий"""
#         for guild_id in GUILD_IDS:
#             guild_obj = discord.Object(id=guild_id)
#             try:
#                 cmds = await self.tree.sync(guild=guild_obj)
#                 log.info(f"🔄 Синхронизировано {len(cmds)} команд для гильдии {guild_id}")
#             except discord.HTTPException as e:
#                 if e.status == 429:
#                     wait_time = getattr(e, "retry_after", 5)
#                     log.warning(f"⚠ Rate limit, жду {wait_time} сек...")
#                     await asyncio.sleep(wait_time)
#                     return await self.safe_sync()
#                 else:
#                     log.error(f"❌ Ошибка синхры для {guild_id}: {e}")
#         self.synced = True

# bot = MyBot(command_prefix=PREFIX, intents=intents, help_command=None)

# # ========= Декораторы =========
# def is_owner():
#     async def predicate(ctx: commands.Context):
#         return ctx.author.id == OWNER_ID if OWNER_ID else await bot.is_owner(ctx.author)
#     return commands.check(predicate)

# # ========= События =========
# @bot.event
# async def on_ready():
#     log.info(f"✅ Бот готов: {bot.user} (ID: {bot.user.id})")
#     log.info(f"📌 Разрешённые гильдии: {GUILD_IDS}")
#     if not bot.synced:
#         await bot.safe_sync()

# @bot.event
# async def on_connect():
#     log.info("🔌 Подключено к Discord")
#     if not bot.synced:
#         await bot.safe_sync()

# @bot.event
# async def on_resumed():
#     log.info("♻ Соединение восстановлено")
#     await bot.safe_sync()

# # ========= Команды =========
# @bot.tree.command(name="ping", description="Проверка доступности бота", guilds=[discord.Object(id=g) for g in GUILD_IDS])
# @app_commands.guild_only()
# async def ping_slash(interaction: discord.Interaction):
#     await interaction.response.send_message(f"Pong! 🏓 {round(bot.latency*1000)}мс", ephemeral=True)

# @bot.tree.command(name="help", description="Показать список всех команд", guilds=[discord.Object(id=g) for g in GUILD_IDS])
# @app_commands.guild_only()
# async def help_slash(interaction: discord.Interaction):
#     guild_cmds = await bot.tree.fetch_commands(guild=interaction.guild)
#     embed = discord.Embed(
#         title="📜 Список команд",
#         description=f"Префикс бота: `{PREFIX}`",
#         color=discord.Color.blue()
#     )
#     if guild_cmds:
#         embed.add_field(
#             name="Slash-команды",
#             value="\n".join(f"/{c.name} — {c.description or 'без описания'}" for c in guild_cmds),
#             inline=False
#         )
#     prefix_cmds = [f"{PREFIX}{cmd.name} — {cmd.help or 'без описания'}" for cmd in bot.commands if not cmd.hidden]
#     if prefix_cmds:
#         embed.add_field(name="Префиксные команды", value="\n".join(prefix_cmds), inline=False)
#     await interaction.response.send_message(embed=embed, ephemeral=True)

# # ========= Диагностика =========
# @bot.command(name="inspect_cmds")
# @is_owner()
# async def inspect_cmds(ctx: commands.Context):
#     guild = ctx.guild
#     if not guild or guild.id not in GUILD_IDS:
#         return await ctx.reply("❌ Эта команда недоступна в этой гильдии")
#     guild_api = await bot.tree.fetch_commands(guild=guild)
#     guild_local = bot.tree.get_commands(guild=guild) or []
#     lines = [
#         f"🧩 Guild API: {len(guild_api)}",
#         "    " + ", ".join(f"/{c.name}" for c in guild_api) if guild_api else "    —",
#         f"🧭 Guild LOCAL: {len(guild_local)}",
#         "    " + ", ".join(f"/{c.name}" for c in guild_local) if guild_local else "    —",
#     ]
#     await ctx.reply("**INSPECT**\n" + "\n".join(lines))

# @bot.command(name="sync_guild")
# @is_owner()
# async def sync_guild(ctx: commands.Context):
#     if ctx.guild and ctx.guild.id in GUILD_IDS:
#         await bot.tree.sync(guild=ctx.guild)
#         await ctx.reply(f"🔄 Синхронизировал команды для {ctx.guild.name}")
#     else:
#         await ctx.reply("❌ Эта гильдия не в списке разрешённых")

# @bot.command(name="sync_all")
# @is_owner()
# async def sync_all(ctx: commands.Context):
#     await bot.safe_sync()
#     await ctx.reply("✅ Все разрешённые гильдии синхронизированы")

# # ========= Загрузка когов =========
# async def load_cogs(bot_instance: commands.Bot):
#     if not os.path.isdir(COGS_DIR):
#         log.warning(f"⚠ Папка '{COGS_DIR}' не найдена")
#         return
#     for fname in os.listdir(COGS_DIR):
#         if fname.endswith(".py") and not fname.startswith("_"):
#             ext = f"{COGS_DIR.replace('/', '.')}.{fname[:-3]}"
#             try:
#                 await bot_instance.load_extension(ext)
#                 log.info(f"✅ Загружен cog: {ext}")
#             except Exception as e:
#                 log.error(f"❌ Ошибка загрузки {ext}: {e}")

# # ========= Запуск =========
# async def main():
#     async with bot:
#         await bot.start(TOKEN)

# if __name__ == "__main__":
#     try:
#         asyncio.run(main())
#     except KeyboardInterrupt:
#         log.info("🛑 Остановка бота")
#         sys.exit(0)





import os
import sys
import logging
import asyncio
from typing import Optional, List
import discord
from discord import app_commands
from discord.ext import commands

# ========= Конфиг =========
TOKEN: Optional[str] = os.getenv("DISCORD_TOKEN")
PREFIX: str = os.getenv("DISCORD_PREFIX", "!")
OWNER_ID: Optional[int] = int(os.getenv("DISCORD_OWNER_ID", "0")) or None
DEBUG_GUILD_ID: Optional[int] = int(os.getenv("DISCORD_DEBUG_GUILD_ID", "0")) or None
COGS_DIR: str = os.getenv("COGS_DIR", "cogs")

# Список разрешённых гильдий
ALLOWED_GUILD_IDS: List[int] = [
    int(x) for x in os.getenv("DISCORD_ALLOWED_GUILDS", "").split(",") if x.strip().isdigit()
]
if not ALLOWED_GUILD_IDS and DEBUG_GUILD_ID:
    ALLOWED_GUILD_IDS = [DEBUG_GUILD_ID]
GUILD_OBJS = [discord.Object(id=g) for g in ALLOWED_GUILD_IDS]

if not TOKEN:
    raise RuntimeError("❌ DISCORD_TOKEN не установлена.")

# ========= Логи =========
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
log = logging.getLogger("bot")

# ========= Интенты =========
intents = discord.Intents.default()
intents.message_content = True

# ========= Бот =========
class MyBot(commands.Bot):
    async def setup_hook(self):
        await load_cogs(self)
        await self.safe_sync()

    async def safe_sync(self):
        """Синхронизируем команды только для разрешённых гильдий"""
        if not GUILD_OBJS:
            log.error("❌ Нет разрешённых гильдий — синхра невозможна.")
            return
        for g in GUILD_OBJS:
            for attempt in range(3):
                try:
                    cmds = await self.tree.sync(guild=g)
                    log.info("🔄 Синхронизировано %d команд для guild=%s (попытка %d)", len(cmds), g.id, attempt+1)
                    break
                except discord.HTTPException as e:
                    if getattr(e, "status", None) == 429:
                        wait_time = getattr(e, "retry_after", 5) + 2
                        log.warning("⚠ Rate limit на sync (guild=%s), жду %.1f сек", g.id, wait_time)
                        await asyncio.sleep(wait_time)
                    else:
                        log.error("❌ Ошибка sync для guild=%s: %s", g.id, e)
                        if attempt == 2:
                            log.error("❌ Не удалось синхронизировать guild=%s после 3 попыток", g.id)

bot = MyBot(command_prefix=PREFIX, intents=intents, help_command=None)

# ========= Чек владельца =========
def is_owner():
    async def predicate(ctx: commands.Context):
        if OWNER_ID is not None:
            return ctx.author.id == OWNER_ID
        return await bot.is_owner(ctx.author)
    return commands.check(predicate)

# ========= Slash: ping =========
@bot.tree.command(name="ping", description="Проверка работоспособности бота", guilds=GUILD_OBJS)
@app_commands.guild_only()
async def ping(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong! Задержка: {latency}мс", ephemeral=True)

# ========= Slash: help =========
@bot.tree.command(name="help", description="Показать список команд", guilds=GUILD_OBJS)
@app_commands.guild_only()
async def help_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="📜 Доступные команды",
        description=f"Префикс бота: `{PREFIX}`",
        color=discord.Color.blue()
    )
    guild_cmds = await bot.tree.fetch_commands(guild=interaction.guild)
    if guild_cmds:
        embed.add_field(
            name="Слэш-команды",
            value="\n".join(f"• `/{c.name}` — {c.description or 'без описания'}" for c in guild_cmds),
            inline=False
        )
    prefix_cmds = [f"• `{PREFIX}{c.name}` — {c.help or 'без описания'}" for c in bot.commands if not c.hidden]
    if prefix_cmds:
        embed.add_field(name="Префиксные команды", value="\n".join(prefix_cmds), inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)

# ========= Обработчик ошибок дерева =========
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.CommandNotFound):
        if interaction.guild and interaction.guild.id in ALLOWED_GUILD_IDS:
            await bot.tree.sync(guild=interaction.guild)
            try:
                await interaction.response.send_message("🔄 Обновил команды для сервера. Попробуй ещё раз.", ephemeral=True)
            except discord.InteractionResponded:
                await interaction.followup.send("🔄 Обновил команды для сервера. Попробуй ещё раз.", ephemeral=True)
            return
    if isinstance(error, app_commands.NoPrivateMessage):
        msg = "Эта команда доступна только на сервере."
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)

# ========= Префикс: sync =========
@bot.command(name="sync_guild")
@is_owner()
@commands.guild_only()
async def sync_guild(ctx: commands.Context):
    if ctx.guild and ctx.guild.id in ALLOWED_GUILD_IDS:
        await bot.tree.sync(guild=ctx.guild)
        await ctx.reply("🔄 Команды синхронизированы для этой гильдии.")
    else:
        await ctx.reply("❌ Эта гильдия не в списке разрешённых.")

@bot.command(name="sync_all")
@is_owner()
async def sync_all(ctx: commands.Context):
    await bot.safe_sync()
    await ctx.reply("🌍 Пересинхронизированы все разрешённые гильдии.")

# ========= Загрузка когов =========
async def load_cogs(bot_instance: commands.Bot):
    if not os.path.isdir(COGS_DIR):
        log.warning(f"Папка с когами '{COGS_DIR}' не найдена.")
        return
    for fname in os.listdir(COGS_DIR):
        if not fname.endswith(".py") or fname.startswith("_"):
            continue
        ext = f"{COGS_DIR.replace('/', '.').replace('\\\\', '.')}.{fname[:-3]}"
        try:
            await bot_instance.load_extension(ext)
            log.info("✅ Загружен cog: %s", ext)
        except Exception as e:
            log.exception("❌ Не удалось загрузить %s: %s", ext, e)

# ========= on_ready =========
@bot.event
async def on_ready():
    log.info("Бот запущен как %s (ID: %s)", bot.user, bot.user.id)

# ========= Запуск =========
async def main():
    async with bot:
        try:
            await bot.start(TOKEN)
        except discord.LoginFailure:
            log.critical("Неверный токен бота")
            sys.exit(1)
        except KeyboardInterrupt:
            log.info("Остановка по Ctrl+C")
            sys.exit(0)

if __name__ == "__main__":
    asyncio.run(main())
