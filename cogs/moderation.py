from discord.ext import commands
import discord
from datetime import datetime

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # --- Основная очистка ---
    @commands.guild_only()  # <-- только в гильдиях
    @commands.hybrid_command(
        name="purge",
        description="Удалить сообщения (по количеству, пользователю или слову, до 14 дней)"
    )
    
    @commands.guild_only()  # <-- только в гильдиях
    @commands.has_permissions(manage_messages=True)
    async def purge(
        self,
        ctx: commands.Context,
        amount: int,
        member: discord.Member = None,
        *,
        contains: str = None
    ):
        """
        Удаляет сообщения до 14 дней.
        amount   — сколько сообщений удалять
        member   — фильтр по пользователю
        contains — фильтр по слову/фразе
        """

        if ctx.interaction:
            await ctx.interaction.response.defer(ephemeral=True)

        def check(msg: discord.Message):
            if member and msg.author != member:
                return False
            if contains and contains.lower() not in msg.content.lower():
                return False
            return True

        deleted = await ctx.channel.purge(limit=amount + 1, check=check)

        result_text = f"🧹 Удалено {len(deleted) - 1} сообщений."

        if ctx.interaction:
            await ctx.interaction.followup.send(result_text, ephemeral=True)
        else:
            await ctx.send(result_text, delete_after=8)

    # --- Очистка сообщений старше 14 дней ---
    @commands.guild_only()  # <-- только в гильдиях
    @commands.hybrid_command(
        name="purge_before",
        description="Удалить сообщения до указанной даты (в обход 14-дневного ограничения)"
    )
    @commands.has_permissions(manage_messages=True)
    async def purge_before(
        self,
        ctx: commands.Context,
        date: str,  # формат: 2024-07-20
        member: discord.Member = None,
        *,
        contains: str = None
    ):
        """
        Удаляет сообщения ДО определённой даты (YYYY-MM-DD), без лимита 14 дней.
        member   — фильтр по пользователю
        contains — фильтр по слову/фразе
        """
        if ctx.interaction:
            await ctx.interaction.response.defer(ephemeral=True)

        try:
            before_date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            msg = "❌ Неверный формат даты. Используйте `YYYY-MM-DD`."
            if ctx.interaction:
                await ctx.interaction.followup.send(msg, ephemeral=True)
            else:
                await ctx.send(msg, delete_after=8)
            return

        def check(msg: discord.Message):
            if msg.created_at >= before_date:
                return False
            if member and msg.author != member:
                return False
            if contains and contains.lower() not in msg.content.lower():
                return False
            return True

        deleted_count = 0
        async for msg in ctx.channel.history(limit=None, oldest_first=False):
            if check(msg):
                await msg.delete()
                deleted_count += 1

        result_text = f"🧹 Удалено {deleted_count} сообщений до {before_date.strftime('%Y-%m-%d')}."

        if ctx.interaction:
            await ctx.interaction.followup.send(result_text, ephemeral=True)
        else:
            await ctx.send(result_text, delete_after=8)

    # --- Обработка ошибок ---
    @purge.error
    @purge_before.error
    async def purge_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            msg = "❌ У вас нет прав на удаление сообщений."
        elif isinstance(error, commands.MissingRequiredArgument):
            msg = "❌ Укажите необходимые аргументы команды."
        else:
            raise error

        if ctx.interaction:
            if not ctx.interaction.response.is_done():
                await ctx.interaction.response.send_message(msg, ephemeral=True)
            else:
                await ctx.interaction.followup.send(msg, ephemeral=True)
        else:
            await ctx.send(msg, delete_after=8)


async def setup(bot):
    await bot.add_cog(Moderation(bot))


# import discord
# from discord.ext import commands
# from datetime import datetime

# class Moderation(commands.Cog):
#     def __init__(self, bot):
#         self.bot = bot

#     # --- Основная очистка ---
#     @commands.command(
#         name="purge",
#         help="Удалить сообщения (по количеству, пользователю или слову, до 14 дней)"
#     )
#     @commands.guild_only()
#     @commands.has_permissions(manage_messages=True)
#     async def purge(
#         self,
#         ctx: commands.Context,
#         amount: int,
#         member: discord.Member = None,
#         *,
#         contains: str = None
#     ):
#         """
#         Удаляет сообщения до 14 дней.
#         amount   — сколько сообщений удалять
#         member   — фильтр по пользователю
#         contains — фильтр по слову/фразе
#         """
#         def check(msg: discord.Message):
#             if member and msg.author != member:
#                 return False
#             if contains and contains.lower() not in msg.content.lower():
#                 return False
#             return True

#         deleted = await ctx.channel.purge(limit=amount + 1, check=check)
#         await ctx.send(f"🧹 Удалено {len(deleted) - 1} сообщений.", delete_after=8)

#     # --- Очистка сообщений старше 14 дней ---
#     @commands.command(
#         name="purge_before",
#         help="Удалить сообщения до указанной даты (в обход 14-дневного ограничения)"
#     )
#     @commands.guild_only()
#     @commands.has_permissions(manage_messages=True)
#     async def purge_before(
#         self,
#         ctx: commands.Context,
#         date: str,  # формат: 2024-07-20
#         member: discord.Member = None,
#         *,
#         contains: str = None
#     ):
#         """
#         Удаляет сообщения ДО определённой даты (YYYY-MM-DD), без лимита 14 дней.
#         member   — фильтр по пользователю
#         contains — фильтр по слову/фразе
#         """
#         try:
#             before_date = datetime.strptime(date, "%Y-%m-%d")
#         except ValueError:
#             await ctx.send("❌ Неверный формат даты. Используйте `YYYY-MM-DD`.", delete_after=8)
#             return

#         def check(msg: discord.Message):
#             if msg.created_at >= before_date:
#                 return False
#             if member and msg.author != member:
#                 return False
#             if contains and contains.lower() not in msg.content.lower():
#                 return False
#             return True

#         deleted_count = 0
#         async for msg in ctx.channel.history(limit=None, oldest_first=False):
#             if check(msg):
#                 try:
#                     await msg.delete()
#                     deleted_count += 1
#                 except discord.HTTPException:
#                     continue

#         await ctx.send(f"🧹 Удалено {deleted_count} сообщений до {before_date.strftime('%Y-%m-%d')}.", delete_after=8)

#     # --- Обработка ошибок ---
#     @purge.error
#     @purge_before.error
#     async def purge_error(self, ctx, error):
#         if isinstance(error, commands.MissingPermissions):
#             msg = "❌ У вас нет прав на удаление сообщений."
#         elif isinstance(error, commands.MissingRequiredArgument):
#             msg = "❌ Укажите необходимые аргументы команды."
#         else:
#             raise error

#         await ctx.send(msg, delete_after=8)


# async def setup(bot):
#     await bot.add_cog(Moderation(bot))
