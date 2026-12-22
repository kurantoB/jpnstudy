import discord
from discord.ext import commands, tasks
import logging
from dotenv import load_dotenv
import os
import json
import random
from datetime import time, timedelta, timezone
from pathlib import Path

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
# intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

SERVER_CONFIG = {
    1580474477563740192: {
        "notification_channel": 1581515891932139520,
        "roles": {
            "beginner": 1584441856303960094,
            "standard": 1581507109713875145
        }
    }
}

VOCAB_CONFIG = {
    # 1580474477563740192: {
    #     "notification_channel": 1581515891932139520,
    #     "roles": {
    #         "vocab": 1585007863313596617
    #     }
    # },
    1584436637495070763: {
        "notification_channel": 1584436638417682474,
        "roles": {
            "vocab": 1585014915108966571
        }
    },
}

DIALOGUE_SERVER_CONFIG = {
    1584436637495070763: {
        "notification_channel": 1584436638417682474,
    }
}

BEGINNER = 0
STANDARD = 1

# Basic Grammer Sections
beginner_jpn_data_collection = []

# Other Categories
standard_jpn_data_collection = []

# World of the Day
jpn_wod_collection = []

# Touhou dialogue
dialogue_collection = []

eastern_standard_time = timezone(timedelta(hours=-5), name='EST')

@bot.event
async def on_ready():
    read_jpn_grammar()
    read_jpn_dialogue()
    read_jpn_vocab()
    if not my_task.is_running():
        my_task.start()
    if not my_vocab_task.is_running():
        my_vocab_task.start()
    if not my_dialogue_task.is_running():
        my_dialogue_task.start()
    print(f'{bot.user.name} ready.')

def read_jpn_grammar():
    jpn_data = read_jpn_json('jpn.json')
    for jpn_data_item in jpn_data:
        category = jpn_data_item.get('category')
        is_basic_grammar = category == "Basic Grammar"
        standard_category_bank = None
        if not is_basic_grammar:
            standard_category_bank = []
            standard_jpn_data_collection.append(standard_category_bank)
        for section in jpn_data_item.get('bank'):
            basic_grammar_section_bank = None
            if is_basic_grammar:
                basic_grammar_section_bank = []
                beginner_jpn_data_collection.append(basic_grammar_section_bank)
            for subbank_item in section.get('bank'):
                grammar_point = {
                    'category': category,
                    'section': section.get('section'),
                    'subsection': subbank_item.get('subsection'),
                    'sentence': subbank_item.get('sentence'),
                    'romaji': subbank_item.get('romaji'),
                    'translation': subbank_item.get('translation')
                }
                if is_basic_grammar:
                    basic_grammar_section_bank.append(grammar_point)
                else:
                    standard_category_bank.append(grammar_point)

def read_jpn_vocab():
    jpn_data = read_jpn_json('jlpt_n5_n4_vocabulary.json')
    adj_adv_collection = []
    jpn_wod_collection.append(adj_adv_collection)
    for jpn_data_item in jpn_data:
        if jpn_data_item.get('type') == 'verb':
            jpn_wod_collection.append(jpn_data_item.get('bank'))
        elif jpn_data_item.get('type') == 'adjective' or jpn_data_item.get('type') == 'adverb':
            for adj_adv_item in jpn_data_item.get('bank'):
                adj_adv_collection.append(adj_adv_item)
        elif jpn_data_item.get('type') == 'noun':
            jpn_wod_collection.append(jpn_data_item.get('bank'))


def read_jpn_dialogue():
    jpn_data = read_jpn_json('dialogue.json')
    for jpn_data_item in jpn_data:
        dialogue_collection.append(jpn_data_item)

def read_jpn_json(filename):
    json_path = Path(__file__).resolve().parent / filename
    with json_path.open('r', encoding='utf-8') as json_file:
        return json.load(json_file)

# @bot.event
# async def on_member_join(member):
#     await member.send(f'Welcome to the server {member.name}')

# @bot.event
# async def on_message(message):
#     if message.author == bot.user:
#         return
#     if "shit" in message.content.lower():
#         await message.delete()
#         await message.channel.send(f'{message.author.mention}, please refrain from using inappropriate language.')
#     await bot.process_commands(message)

# @bot.command()
# async def hello(ctx):
#     await ctx.send(f'Hello {ctx.author.mention}!')

# @bot.command()
# async def assign(ctx):
#     role = discord.utils.get(ctx.guild.roles, name='Gamer')
#     if role:
#         await ctx.author.add_roles(role)
#         await ctx.send(f'{ctx.author.mention}, you have been assigned the Gamer role!')
#     else:
#         await ctx.send('Role not found.')

# @bot.command()
# async def remove(ctx):
#     role = discord.utils.get(ctx.guild.roles, name='Gamer')
#     if role:
#         await ctx.author.remove_roles(role)
#         await ctx.send(f'{ctx.author.mention}, you have been removed from the Gamer role!')
#     else:
#         await ctx.send('Role not found.')

# @bot.command()
# @commands.has_role('Gamer')
# async def secret(ctx):
#     await ctx.send('Welcome to the club!')

# @secret.error
# async def secret_error(ctx, error):
#     if isinstance(error, commands.MissingRole):
#         await ctx.send('You do not have permission to do that!')

# @bot.command()
# async def dm(ctx, *, msg):
#     await ctx.author.send(f'You said {msg}')

# @bot.command()
# async def reply(ctx):
#     await ctx.reply('This is a reply to your message!')

# @bot.command()
# async def poll(ctx, *, question):
#     embed = discord.Embed(title="New Poll", description=question)
#     poll_message = await ctx.send(embed=embed)
#     await poll_message.add_reaction('👍')
#     await poll_message.add_reaction('👎')

async def run_configured_tasks(server_configs, task_handler):
    for guild_id in server_configs:
        config = server_configs.get(guild_id)
        if config is None:
            print(f"No configuration found for server: {guild_id}")
            continue
        channel_id = config["notification_channel"]
        channel = bot.get_channel(channel_id)
        if channel is None:
            print(f"Channel {channel_id} not found in server {guild_id}.")
            continue
        await task_handler(channel, config)

@tasks.loop(time=[
    time(hour=0, minute=0, tzinfo=eastern_standard_time),
    time(hour=12, minute=0, tzinfo=eastern_standard_time),
])
# @tasks.loop(seconds=5)
async def my_task():
    await run_configured_tasks(SERVER_CONFIG, send_grammar_tasks)

async def send_grammar_tasks(channel, config):
    await my_task_helper(True, channel, BEGINNER, config["roles"]["beginner"])
    await my_task_helper(True, channel, STANDARD, config["roles"]["standard"])

@bot.command()
async def jpngrammarnow(ctx: commands.Context):
    config = SERVER_CONFIG[ctx.guild.id]
    if config is None:
        print(f"Unknown server: {ctx.guild.id}")
        return
    channel = ctx.guild.get_channel(config['notification_channel'])
    if channel is None:
        print(f"Unable to locate channel: {config['notification_channel']}")

    has_learner_role = False
    if ctx.author.get_role(config["roles"]["beginner"]) is not None:
        await my_task_helper(False, channel, BEGINNER, None)
        has_learner_role = True
    if ctx.author.get_role(config["roles"]["standard"]) is not None:
        await my_task_helper(False, channel, STANDARD, None)
        has_learner_role = True
    if not has_learner_role:
        await channel.send(f'{ctx.author.mention} You do not have a grammar learner role.')

async def my_task_helper(do_ping: bool, channel: discord.abc.GuildChannel, level, role_id):
    headerString = ''
    role = None
    if do_ping:
        if (role_id is None
            or (role := channel.guild.get_role(role_id)) is None):
            print("Role not found.")
        else:
            headerString = role.mention

    if level == BEGINNER:
        jpn_item = random.choice(random.choice(beginner_jpn_data_collection))
    else:
        jpn_item = random.choice(random.choice(standard_jpn_data_collection))

    out_message = format_message(headerString,
                   jpn_item["subsection"],
                   jpn_item["category"] + " >> " + jpn_item["section"],
                   jpn_item["romaji"],
                   jpn_item["sentence"],
                   jpn_item["translation"])

    await channel.send(out_message)

def format_message(headerString, subsection, category_section, romaji, sentence, translation):
    message_string = ''
    
    if headerString is not None:
        message_string += headerString + '\n'
    if subsection is not None:
        message_string += '# ' + subsection + '\n'
    else:
        message_string += '# ' + category_section + '\n'
    message_string += '# ' + sentence + '\n'
    message_string += '```' + romaji + '\n'
    message_string += translation + '```\n'
    if subsection is not None:
        message_string += "-# Found in: " + category_section

    return message_string

@tasks.loop(time=[
    time(hour=12, minute=0, tzinfo=eastern_standard_time)
])
# @tasks.loop(seconds=5)
async def my_vocab_task():
    await run_configured_tasks(VOCAB_CONFIG, send_vocab_task)

async def send_vocab_task(channel, config):
    await my_vocab_task_helper(True, channel, config["roles"]["vocab"])

async def my_vocab_task_helper(do_ping: bool, channel: discord.abc.GuildChannel, role_id):
    headerString = ''
    role = None
    if do_ping:
        if (role_id is None
            or (role := channel.guild.get_role(role_id)) is None):
            print("Role not found.")
        else:
            headerString = role.mention

    jpn_item = random.choice(random.choice(jpn_wod_collection))

    message_string = ''

    if headerString is not None:
        message_string += headerString + '\n'
    message_string += '# ' + jpn_item.get('term') + '\n'
    message_string += jpn_item.get('definition') + '\n'
    message_string += '```' + jpn_item.get('exampleSentence') + '\n'
    message_string += jpn_item.get('exampleSentenceTranslation') + '```\n'

    await channel.send(message_string)

@bot.command()
async def jpnvocabnow(ctx: commands.Context):
    config = VOCAB_CONFIG[ctx.guild.id]
    if config is None:
        print(f"Unknown server: {ctx.guild.id}")
        return
    channel = ctx.guild.get_channel(config['notification_channel'])
    if channel is None:
        print(f"Unable to locate channel: {config['notification_channel']}")
    
    await my_vocab_task_helper(False, channel, None)

@tasks.loop(time=[
    time(hour=18, minute=0, tzinfo=eastern_standard_time)
])
# @tasks.loop(seconds=20)
async def my_dialogue_task():
    await run_configured_tasks(DIALOGUE_SERVER_CONFIG, send_dialogue_task)

async def send_dialogue_task(channel, config):
    dialogue_item = random.choice(dialogue_collection)
    
    message_string = '# ' + dialogue_item.get('characters') + '\n'
    do_italic = False
    for speech in dialogue_item.get('dialogue'):
        if do_italic:
            message_string += '_' + speech.get('sentence') + '_\n'
        else:
            message_string += speech.get('sentence') + '\n'
        do_italic = not do_italic
    message_string += '\n'
    
    do_italic = False
    for speech in dialogue_item.get('dialogue'):
        if do_italic:
            message_string += '_' + speech.get('romaji') + '_\n'
        else:
            message_string += speech.get('romaji') + '\n'
        do_italic = not do_italic
    message_string += '\n'

    do_italic = False
    for speech in dialogue_item.get('dialogue'):
        if do_italic:
            message_string += '_' + speech.get('translation') + '_\n'
        else:
            message_string += speech.get('translation') + '\n'
        do_italic = not do_italic
    
    await channel.send(message_string)

bot.run(TOKEN, log_handler=handler, log_level=logging.DEBUG)