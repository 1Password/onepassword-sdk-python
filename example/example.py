import asyncio
import os
import uuid
from pathlib import Path

# [developer-docs.sdk.python.sdk-import]-start
from onepassword import *

# [developer-docs.sdk.python.sdk-import]-end
from onepassword import CreateEnvironmentSecretInput, EditEnvironmentSecretInput
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization


async def main():
    # [developer-docs.sdk.python.client-initialization]-start
    # Get your service account token from the OP_SERVICE_ACCOUNT_TOKEN environment variable
    token = os.getenv("OP_SERVICE_ACCOUNT_TOKEN")

    # Create an authenticated client
    client = await Client.authenticate(
        auth=token,
        # Set to your own integration name and version
        integration_name="My 1Password Integration",
        integration_version="v1.0.0",
    )
    # [developer-docs.sdk.python.client-initialization]-end

    vault_id = os.getenv("OP_VAULT_ID")
    if vault_id is None:
        raise Exception("OP_VAULT_ID environment variable is not set")

    # [developer-docs.sdk.python.list-items]-start
    # List items
    overviews = await client.items.list(vault_id)
    for overview in overviews:
        print(f"{overview.title} ({overview.id})")
    # [developer-docs.sdk.python.list-items]-end

    # [developer-docs.sdk.python.use-item-filters]-start
    # List items using item filters
    archived_overviews = await client.items.list(
        vault_id,
        ItemListFilterByState(
            content=ItemListFilterByStateInner(active=False, archived=True)
        ),
    )
    for overview in archived_overviews:
        print(f"{overview.title} ({overview.id})")
    # [developer-docs.sdk.python.use-item-filters]-end

    # [developer-docs.sdk.python.validate-secret-reference]-start
    # Validate a secret reference
    try:
        Secrets.validate_secret_reference("op://vault-id/item-id/field-id")
    except Exception as error:
        print(error)
    # [developer-docs.sdk.python.validate-secret-reference]-end

    # [developer-docs.sdk.python.create-item]-start
    # Create an item
    to_create = ItemCreateParams(
        title="MyName",
        category=ItemCategory.LOGIN,
        vault_id=vault_id,
        fields=[
            ItemField(
                id="username",
                title="username",
                field_type=ItemFieldType.TEXT,
                value="my-username",
            ),
            ItemField(
                id="password",
                title="password",
                field_type=ItemFieldType.CONCEALED,
                value="my-password",
            ),
            ItemField(
                id="onetimepassword",
                title="one-time-password",
                field_type=ItemFieldType.TOTP,
                section_id="totpsection",
                value="otpauth://totp/my-example-otp?secret=jncrjgbdjnrncbjsr&issuer=1Password",
            ),
        ],
        sections=[
            ItemSection(id="", title=""),
            ItemSection(id="totpsection", title=""),
        ],
        tags=["test tag 1", "test tag 2"],
        websites=[
            Website(
                label="my custom website",
                url="https://example.com",
                autofill_behavior=AutofillBehavior.NEVER,
            )
        ],
    )
    created_item = await client.items.create(to_create)
    print(f'Created item "{created_item.title}" ({created_item.id})')
    # [developer-docs.sdk.python.create-item]-end

    # [developer-docs.sdk.python.resolve-secret]-start
    # Fetch a secret using a secret reference
    value = await client.secrets.resolve(
        f"op://{created_item.vault_id}/{created_item.id}/username"
    )
    print(value)
    # [developer-docs.sdk.python.resolve-secret]-end

    # [developer-docs.sdk.python.resolve-totp-code]-start
    # Fetch a one-time password code using a secret reference
    code = await client.secrets.resolve(
        f"op://{created_item.vault_id}/{created_item.id}/TOTP_onetimepassword?attribute=totp"
    )
    print(code)
    # [developer-docs.sdk.python.resolve-totp-code]-end
    await resolve_all_secrets(
        client, created_item.vault_id, created_item.id, "username", "password"
    )
    # [developer-docs.sdk.python.get-totp-item-crud]-start
    # Get a one-time password code from an item
    for f in created_item.fields:
        if f.field_type == "Totp":
            if f.details.content.error_message is not None:
                print(f.details.content.error_message)
            else:
                print(f.details.content.code)
    # [developer-docs.sdk.python.get-totp-item-crud]-end

    # [developer-docs.sdk.python.get-item]-start
    # Get an item
    item = await client.items.get(created_item.vault_id, created_item.id)
    print(f'Retrieved item "{item.title}" ({item.id})')
    # [developer-docs.sdk.python.get-item]-end

    # [developer-docs.sdk.python.update-item]-start
    # Update an item
    item.fields[0].value = "new_value"
    item.websites.append(
        Website(
            label="my custom website 2",
            url="https://example2.com",
            autofill_behavior=AutofillBehavior.NEVER,
        ),
    )
    updated_item = await client.items.put(item)
    print(f"Updated item: {updated_item.title} ({updated_item.id})")
    # [developer-docs.sdk.python.update-item]-end

    # [developer-docs.sdk.python.generate-pin-password]-start
    # Generate a PIN password
    pin_password = Secrets.generate_password(
        PasswordRecipePin(parameters=PasswordRecipePinInner(length=8))
    )
    print(pin_password)
    # [developer-docs.sdk.python.generate-pin-password]-end

    # [developer-docs.sdk.python.generate-memorable-password]-start
    # Generate a memorable password
    memorable_password = Secrets.generate_password(
        PasswordRecipeMemorable(
            parameters=PasswordRecipeMemorableInner(
                separatorType=SeparatorType.UNDERSCORES,
                wordListType=WordListType.SYLLABLES,
                capitalize=False,
                wordCount=3,
            )
        ),
    )
    print(memorable_password)
    # [developer-docs.sdk.python.generate-memorable-password]-end

    # [developer-docs.sdk.python.generate-random-password]-start
    # Generate a random password
    random_password = Secrets.generate_password(
        PasswordRecipeRandom(
            parameters=PasswordRecipeRandomInner(
                length=10,
                includeDigits=False,
                includeSymbols=False,
            )
        ),
    )
    print(random_password)
    # [developer-docs.sdk.python.generate-random-password]-end

    await share_item(client, updated_item.vault_id, updated_item.id)

    await create_ssh_key_item(client, vault_id)

    await create_and_replace_document_item(client, vault_id)

    await create_attach_and_delete_file_field_item(client, vault_id)

    await archive_item(client, updated_item.vault_id, updated_item.id)

    # [developer-docs.sdk.python.delete-item]-start
    # Delete an item
    await client.items.delete(created_item.vault_id, updated_item.id)
    print(
        f"Item {updated_item.id} successfully deleted from vault {created_item.vault_id}."
    )
    # [developer-docs.sdk.python.delete-item]-end

    await showcase_vault_operations(client)

    await showcase_batch_item_operations(client, vault_id)

    environment_id = os.environ.get("OP_ENVIRONMENT_ID")
    if environment_id is not None:
        # [developer-docs.sdk.python.get-environment-variables]-start
        # Read variables from a 1Password Environment
        environment = await client.environments.get_variables(environment_id)
        for variable in environment.variables:
            print(f"{variable.name}: {variable.value} (masked: {variable.masked})")
        # [developer-docs.sdk.python.get-environment-variables]-end

    if os.environ.get("OP_ENVIRONMENTS_EXAMPLE"):
        await manage_environments(client)


async def showcase_vault_operations(client: Client):
    # [developer-docs.sdk.python.create-vault]-start
    # Create a vault
    vault_create_params = VaultCreateParams(
        title="Python SDK Vault",
        description="A description",
        allow_admins_access=False,
    )
    created_vault = await client.vaults.create(vault_create_params)
    print(f"Created vault: {created_vault.id} - {created_vault.title}")
    # [developer-docs.sdk.python.create-vault]-end

    # [developer-docs.sdk.python.get-vault-overview]-start
    # Get a vault overview
    vault_overview = await client.vaults.get_overview(created_vault.id)
    print(vault_overview)
    # [developer-docs.sdk.python.get-vault-overview]-end

    # [developer-docs.sdk.python.update-vault]-start
    # Update a vault
    update_params = VaultUpdateParams(
        title="Python SDK Updated Name",
        description="Updated description",
    )

    updated_vault = await client.vaults.update(created_vault.id, update_params)
    print(
        f'Updated vault "{updated_vault.title}" ({updated_vault.id}): '
        f"{updated_vault.description!r}"
    )
    # [developer-docs.sdk.python.update-vault]-end

    # [developer-docs.sdk.python.get-vault-details]-start
    # Get a vault
    get_params = VaultGetParams(
        accessors=True,
    )

    vault = await client.vaults.get(created_vault.id, get_params)
    print(f"Retrieved vault: {vault.id} - {vault.title}")
    # [developer-docs.sdk.python.get-vault-details]-end

    # [developer-docs.sdk.python.delete-vault]-start
    # Delete a vault
    await client.vaults.delete(created_vault.id)
    print(f"Vault {created_vault.id} successfully deleted.")
    # [developer-docs.sdk.python.delete-vault]-end

    # [developer-docs.sdk.python.list-vault]-start
    # List vaults
    vaults = await client.vaults.list()
    for vault in vaults:
        print(f"{vault.title} ({vault.id})")
    # [developer-docs.sdk.python.list-vault]-end


async def showcase_batch_item_operations(client: Client, vault_id: str):
    # [developer-docs.sdk.python.batch-create-items]-start
    items_to_create = []
    for i in range(1, 4):
        items_to_create.append(
            ItemCreateParams(
                title="My Login Item {}".format(i),
                category=ItemCategory.LOGIN,
                vault_id=vault_id,
                fields=[
                    ItemField(
                        id="username",
                        title="username",
                        field_type=ItemFieldType.TEXT,
                        value="my-username",
                    ),
                    ItemField(
                        id="password",
                        title="password",
                        field_type=ItemFieldType.CONCEALED,
                        value="my-password",
                    ),
                    ItemField(
                        id="onetimepassword",
                        title="one-time-password",
                        field_type=ItemFieldType.TOTP,
                        section_id="totpsection",
                        value="otpauth://totp/my-example-otp?secret=jncrjgbdjnrncbjsr&issuer=1Password",
                    ),
                ],
                sections=[
                    ItemSection(id="", title=""),
                    ItemSection(id="totpsection", title=""),
                ],
                tags=["test tag 1", "test tag 2"],
                websites=[
                    Website(
                        label="my custom website",
                        url="https://example.com",
                        autofill_behavior=AutofillBehavior.NEVER,
                    )
                ],
            )
        )

    # Batch create all items in the same vault
    batchCreateResponse = await client.items.create_all(vault_id, items_to_create)

    item_ids = []
    for res in batchCreateResponse.individual_responses:
        if res.content is not None:
            print('Created item "{}" ({})'.format(res.content.title, res.content.id))
            item_ids.append(res.content.id)
        elif res.error is not None:
            print("[Batch create] Something went wrong: {}".format(res.error))
    # [developer-docs.sdk.python.batch-create-items]-end

    # [developer-docs.sdk.python.batch-get-items]-start
    # Get multiple items from the same vault
    batchGetReponse = await client.items.get_all(vault_id, item_ids)
    for res in batchGetReponse.individual_responses:
        if res.content is not None:
            print('Obtained item "{}" ({})'.format(res.content.title, res.content.id))
        elif res.error is not None:
            print("[Batch get] Something went wrong: {}".format(res.error))
    # [developer-docs.sdk.python.batch-get-items]-end

    # [developer-docs.sdk.python.batch-delete-items]-start
    # Delete multiple items from the same vault
    batchDeleteResponse = await client.items.delete_all(vault_id, item_ids)
    for id, res in batchDeleteResponse.individual_responses.items():
        if res.error is not None:
            print("[Batch delete] Something went wrong: {}".format(res.error))
        else:
            print("Deleted item {}".format(id))
    # [developer-docs.sdk.python.batch-delete-items]-end


async def archive_item(client: Client, vault_id: str, item_id: str):
    # [developer-docs.sdk.python.archive-item]-start
    # Archive an item
    await client.items.archive(vault_id, item_id)
    print(f"Item {item_id} successfully archived from vault {vault_id}.")
    # [developer-docs.sdk.python.archive-item]-end


async def share_item(client: Client, vault_id: str, item_id: str):
    # [developer-docs.sdk.python.item-share-get-item]-start
    # Get an item to share
    item = await client.items.get(vault_id, item_id)
    print(item)
    # [developer-docs.sdk.python.item-share-get-item]-end

    # [developer-docs.sdk.python.item-share-get-account-policy]-start
    # Get your item sharing account policy
    policy = await client.items.shares.get_account_policy(item.vault_id, item.id)
    print(policy)
    # [developer-docs.sdk.python.item-share-get-account-policy]-end

    # [developer-docs.sdk.python.item-share-validate-recipients]-start
    # Validate item share recipients
    valid_recipients = await client.items.shares.validate_recipients(
        policy, ["agilebits.com"]
    )

    print(valid_recipients)
    # [developer-docs.sdk.python.item-share-validate-recipients]-end

    # [developer-docs.sdk.python.item-share-create-share]-start
    # Create a unique link to share the item
    share_link = await client.items.shares.create(
        item,
        policy,
        ItemShareParams(
            recipients=valid_recipients,
            expireAfter=ItemShareDuration.ONEHOUR,
            oneTimeOnly=False,
        ),
    )

    print(share_link)
    # [developer-docs.sdk.python.item-share-create-share]-end


async def create_ssh_key_item(client: Client, vault_id: str):
    # [developer-docs.sdk.python.create-sshkey-item]-start
    # Generate a 4096-bit RSA private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096,
    )

    # Serialize the private key in PKCS8 format (PEM)
    ssh_key_pkcs8_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    # Create an SSH Key item and add it to a vault
    to_create = ItemCreateParams(
        title="SSH Key Item Created With Python SDK",
        category=ItemCategory.SSHKEY,
        vault_id=vault_id,
        fields=[
            ItemField(
                id="private_key",
                title="private key",
                field_type=ItemFieldType.SSHKEY,
                value=ssh_key_pkcs8_pem,
                sectionId="",
            ),
        ],
        sections=[
            ItemSection(id="", title=""),
        ],
    )
    created_item = await client.items.create(to_create)

    print(created_item.fields[0].value)
    print(created_item.fields[0].details.content.public_key)
    print(created_item.fields[0].details.content.fingerprint)
    print(created_item.fields[0].details.content.key_type)
    # [developer-docs.sdk.python.create-sshkey-item]-end
    await client.items.delete(created_item.vault_id, created_item.id)


async def create_and_replace_document_item(client: Client, vault_id: str):
    # [developer-docs.sdk.python.create-document-item]-start
    # Create a Document item
    to_create = ItemCreateParams(
        title="Document Item Created with Python SDK",
        category=ItemCategory.DOCUMENT,
        vault_id=vault_id,
        sections=[
            ItemSection(id="", title=""),
        ],
        document=DocumentCreateParams(
            name="file.txt", content=Path("./example/file2.txt").read_bytes()
        ),
    )
    created_item = await client.items.create(to_create)
    print(f'Created Document item "{created_item.title}" ({created_item.id})')
    # [developer-docs.sdk.python.create-document-item]-end

    # [developer-docs.sdk.python.replace-document-item]-start
    # Replace the document in the Document item
    replaced_item = await client.items.files.replace_document(
        created_item,
        DocumentCreateParams(
            name="file2.txt", content=Path("./example/file2.txt").read_bytes()
        ),
    )
    print(f'Replaced document in item "{replaced_item.title}".')
    # [developer-docs.sdk.python.replace-document-item]-end

    # [developer-docs.sdk.python.read-document-item]-start
    # Read the content of the Document item
    content = await client.items.files.read(
        replaced_item.vault_id, replaced_item.id, replaced_item.document
    )
    print(content.decode())
    # [developer-docs.sdk.python.read-document-item]-end

    await client.items.delete(replaced_item.vault_id, replaced_item.id)


async def create_attach_and_delete_file_field_item(client: Client, vault_id: str):
    # [developer-docs.sdk.python.create-item-with-file-field]-start
    # Create an item with a file attached in a file field
    to_create = ItemCreateParams(
        title="FileField Item created with Python SDK",
        category=ItemCategory.LOGIN,
        vault_id=vault_id,
        fields=[
            ItemField(
                id="username",
                title="username",
                field_type=ItemFieldType.TEXT,
                value="my-username",
            ),
            ItemField(
                id="password",
                title="password",
                field_type=ItemFieldType.CONCEALED,
                value="my-password",
            ),
        ],
        sections=[
            ItemSection(id="", title=""),
        ],
        files=[
            FileCreateParams(
                name="file.txt",
                content=Path("./example/file2.txt").read_bytes(),
                sectionId="",
                fieldId="file_field",
            )
        ],
    )

    created_item = await client.items.create(to_create)
    print(f'Created item with file attached "{created_item.title}" ({created_item.id})')
    # [developer-docs.sdk.python.create-item-with-file-field]-end

    # [developer-docs.sdk.python.read-file-field]-start
    # Read the content of the file field from an item
    content = await client.items.files.read(
        created_item.vault_id, created_item.id, created_item.files[0].attributes
    )
    print(content.decode())
    # [developer-docs.sdk.python.read-file-field]-end

    # [developer-docs.sdk.python.attach-file-field-item]-start
    # Attach a file field to the item
    attached_item = await client.items.files.attach(
        created_item,
        FileCreateParams(
            name="file2.txt",
            content=Path("./example/file2.txt").read_bytes(),
            sectionId="",
            fieldId="new_file_field",
        ),
    )
    print(f'Attached "file2.txt" to item "{attached_item.title}".')
    # [developer-docs.sdk.python.attach-file-field-item]-end

    # [developer-docs.sdk.python.delete-file-field-item]-start
    # Delete a file field from an item
    deleted_file_item = await client.items.files.delete(
        attached_item,
        attached_item.files[0].section_id,
        attached_item.files[0].field_id,
    )
    print(
        f"Deleted file '{attached_item.files[0].attributes.name}' from item '{deleted_file_item.title}'."
    )
    # [developer-docs.sdk.python.delete-file-field-item]-end

    await client.items.delete(deleted_file_item.vault_id, deleted_file_item.id)


async def resolve_all_secrets(
    client: Client, vault_id: str, item_id: str, field_id: str, field_id2: str
):
    # [developer-docs.sdk.python.resolve-bulk-secret]-start
    # Fetch multiple secrets using secret references
    secrets = await client.secrets.resolve_all(
        [
            f"op://{vault_id}/{item_id}/{field_id}",
            f"op://{vault_id}/{item_id}/{field_id2}",
        ]
    )
    for secret in secrets.individual_responses.values():
        if secret.error is not None:
            print(str(secret.error))
        else:
            print(secret.content.secret)
    # [developer-docs.sdk.python.resolve-bulk-secret]-end


def generate_special_item_fields():
    fields = (
        [
            # [developer-docs.sdk.python.address-field-type]-start
            ItemField(
                id="address",
                title="Address",
                sectionId="",
                field_type=ItemFieldType.ADDRESS,
                value="",
                details=ItemFieldDetailsAddress(
                    content=AddressFieldDetails(
                        street="1234 Main St",
                        city="San Francisco",
                        state="CA",
                        zip="94111",
                        country="USA",
                    ),
                ),
            ),
            # [developer-docs.sdk.python.address-field-type]-end
            # [developer-docs.sdk.python.date-field-type]-start
            ItemField(
                id="date",
                title="Date",
                section_id="",
                field_type=ItemFieldType.DATE,
                value="1998-03-15",
            ),
            # [developer-docs.sdk.python.date-field-type]-end
            # [developer-docs.sdk.python.month-year-field-type]-start
            ItemField(
                id="month_year",
                title="Month Year",
                section_id="",
                field_type=ItemFieldType.MONTHYEAR,
                value="03/1998",
            ),
            # [developer-docs.sdk.python.month-year-field-type]-end
            # [developer-docs.sdk.python.reference-field-type]-start
            ItemField(
                id="Reference",
                title="Reference",
                sectionId="",
                field_type=ItemFieldType.REFERENCE,
                value="f43hnkatjllm5fsfsmgaqdhv7a",
            ),
            # [developer-docs.sdk.python.reference-field-type]-end
            # [developer-docs.sdk.python.totp-field-type]-start
            ItemField(
                id="onetimepassword",
                title="one-time-password",
                section_id="",
                field_type=ItemFieldType.TOTP,
                value="otpauth://totp/my-example-otp?secret=jncrjgbdjnrncbjsr&issuer=1Password",
            ),
            # [developer-docs.sdk.python.totp-field-type]-end
        ],
    )


async def showcase_group_permission_operations(
    client: Client, vault_id: str, group_id: str
):
    # [developer-docs.sdk.python.grant-group-permissions]-start
    # Grant group permissions in a vault
    await client.vaults.grant_group_permissions(
        vault_id=vault_id,
        group_permissions_list=[
            GroupAccess(
                group_id=group_id,
                permissions=READ_ITEMS,
            )
        ],
    )
    print(f"Granted group {group_id} permissions to vault {vault_id}")
    # [developer-docs.sdk.python.grant-group-permissions]-end

    # [developer-docs.sdk.python.update-group-permissions]-start
    # Update group permissions in a vault
    await client.vaults.update_group_permissions(
        group_permissions_list=[
            GroupVaultAccess(
                vault_id=vault_id,
                group_id=group_id,
                permissions=READ_ITEMS | CREATE_ITEMS | UPDATE_ITEMS,
            )
        ],
    )
    print(f"Updated group {group_id} permissions to vault {vault_id}")
    # [developer-docs.sdk.python.update-group-permissions]-end

    # [developer-docs.sdk.python.revoke-group-permissions]-start
    # Revoke a group's permissions in a vault
    await client.vaults.revoke_group_permissions(
        vault_id=vault_id,
        group_id=group_id,
    )
    print(f"Revoked group {group_id}'s permissions in vault {vault_id}")
    # [developer-docs.sdk.python.revoke-group-permissions]-end

    # [developer-docs.sdk.python.get-group]-start
    # Get a group
    group = await client.groups.get(group_id, GroupGetParams(vaultPermissions=False))
    print(group)
    # [developer-docs.sdk.python.get-group]-end


async def manage_environments(client: Client):
    # Use a unique name, so reruns and parallel runs don't collide
    environment_name = f"Python SDK Staging {uuid.uuid4().hex[:8]}"
    new_environment_name = f"{environment_name} (US)"

    environment = await create_environment(client, environment_name)
    deleted = False
    try:
        await get_environment(client, environment_name)
        await list_environments(client)
        await edit_environment(client, environment_name, new_environment_name)
        await create_environment_secret(client, new_environment_name)
        await get_environment_secret(client, new_environment_name)
        await list_environment_secrets(client, new_environment_name)
        await edit_environment_secret(client, new_environment_name)
        await delete_environment_secret(client, new_environment_name)
        await delete_environment(client, new_environment_name)
        deleted = True
    finally:
        # If a step failed, delete the Environment by its ID
        if not deleted:
            await client.environments.delete(environment.id)


async def create_environment(client: Client, environment_name: str) -> Environment:
    # [developer-docs.sdk.python.create-environment]-start
    # Create an Environment
    environment = await client.environments.create(environment_name)
    print(f"Created Environment {environment.name} ({environment.id})")
    # [developer-docs.sdk.python.create-environment]-end
    return environment


async def get_environment(client: Client, environment_name: str):
    # [developer-docs.sdk.python.get-environment]-start
    # Get an Environment by name or ID
    environment = await client.environments.get(environment_name)
    print(
        f"Environment {environment.name} was last updated at {environment.updated_at}"
    )
    # [developer-docs.sdk.python.get-environment]-end


async def list_environments(client: Client):
    # [developer-docs.sdk.python.list-environments]-start
    # List all accessible Environments
    environments = await client.environments.list()
    for environment in environments:
        print(f"{environment.id}: {environment.name}")
    # [developer-docs.sdk.python.list-environments]-end


async def edit_environment(
    client: Client, environment_name: str, new_environment_name: str
):
    # [developer-docs.sdk.python.edit-environment]-start
    # Edit an Environment's name
    environment = await client.environments.edit(environment_name, new_environment_name)
    print(f"Environment name is now {environment.name}")
    # [developer-docs.sdk.python.edit-environment]-end


async def delete_environment(client: Client, environment_name: str):
    # [developer-docs.sdk.python.delete-environment]-start
    # Delete an Environment
    await client.environments.delete(environment_name)
    # [developer-docs.sdk.python.delete-environment]-end


async def create_environment_secret(client: Client, environment_name: str):
    # [developer-docs.sdk.python.create-environment-secret]-start
    # Create a secret in an Environment
    secret = await client.environments.create_secret(
        environment_name,
        CreateEnvironmentSecretInput(
            name="DB_HOST",
            value="localhost",
            concealed=False,
        ),
    )
    print(f"Created secret {secret.name}")
    # [developer-docs.sdk.python.create-environment-secret]-end


async def get_environment_secret(client: Client, environment_name: str):
    # [developer-docs.sdk.python.get-environment-secret]-start
    # Get a secret from an Environment and reveal its value
    secret = await client.environments.get_secret(environment_name, "DB_HOST", True)
    print(f"{secret.name}={secret.value} (concealed: {secret.concealed})")
    # [developer-docs.sdk.python.get-environment-secret]-end

    # Get it without revealing the value. A concealed secret's value comes back empty.
    unrevealed_secret = await client.environments.get_secret(
        environment_name, "DB_HOST", False
    )
    print(
        f"{unrevealed_secret.name}={unrevealed_secret.value} "
        f"(concealed: {unrevealed_secret.concealed})"
    )


async def list_environment_secrets(client: Client, environment_name: str):
    # [developer-docs.sdk.python.list-environment-secrets]-start
    # List the secrets in an Environment and reveal their values
    secrets = await client.environments.list_secrets(environment_name, True)
    for secret in secrets:
        print(f"{secret.name}={secret.value} (concealed: {secret.concealed})")
    # [developer-docs.sdk.python.list-environment-secrets]-end


async def edit_environment_secret(client: Client, environment_name: str):
    # [developer-docs.sdk.python.edit-environment-secret]-start
    # Edit a secret in an Environment
    secret = await client.environments.edit_secret(
        environment_name,
        "DB_HOST",
        EditEnvironmentSecretInput(
            value="db.internal.example.com",
            concealed=True,
        ),
    )
    print(f"Updated secret {secret.name}")
    # [developer-docs.sdk.python.edit-environment-secret]-end


async def delete_environment_secret(client: Client, environment_name: str):
    # [developer-docs.sdk.python.delete-environment-secret]-start
    # Delete a secret from an Environment
    await client.environments.delete_secret(environment_name, "DB_HOST")
    # [developer-docs.sdk.python.delete-environment-secret]-end


if __name__ == "__main__":
    asyncio.run(main())
